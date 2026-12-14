"""Test all models and feature sets on the same test carriers.

There are two training budgets:

* ``same_context`` gives each model the same rows that the foundation model gets as context.
* ``all_rows`` gives the classic models all the training rows. This is their usual use.

With one snapshot, the split is random. With a test snapshot, the models learn from one snapshot and
predict a later one. This is the real underwriting question.

The code writes the results and predictions after each model. Thus you can continue a stopped run.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

from hammerlane import engineering
from hammerlane.features import Dataset
from hammerlane.metrics import evaluate, within_band_auc
from hammerlane.models import REGISTRY

CONTEXT_ONLY = {"limix"}


def _sample(X, y, rows: int | None, seed: int):
    """A random sample of a maximum of ``rows`` rows, with the same label ratio."""
    if rows is None or rows >= len(y):
        return X, y
    X_small, _, y_small, _ = train_test_split(X, y, train_size=rows, stratify=y, random_state=seed)
    return X_small, y_small


def split(train: Dataset, test: Dataset | None, test_rows: int, seed: int):
    """Give (X_train, y_train, X_test, y_test)."""
    if test is None:
        size = min(test_rows, len(train.y) // 2)
        X_train, X_test, y_train, y_test = train_test_split(
            train.X, train.y, test_size=size, stratify=train.y, random_state=seed
        )
        return X_train, y_train, X_test, y_test
    if train.label_end >= test.as_of:
        raise ValueError(
            f"The training labels end on {train.label_end}, after the test date {test.as_of}. "
            "Use snapshots that are 13 months or more apart."
        )
    X_test, y_test = _sample(test.X, test.y, test_rows, seed)
    return train.X, train.y, X_test, y_test


def _plan(models, feature_sets, context_feature_sets, repeats):
    """Put the classic models first, then the slow context-only models."""
    classic = [m for m in models if m not in CONTEXT_ONLY]
    slow = [m for m in models if m in CONTEXT_ONLY]
    for group, sets in ((classic, feature_sets), (slow, context_feature_sets)):
        for seed in range(repeats):
            for feature_set in sets:
                for name in group:
                    # The fleet size model is the same for all feature sets.
                    if name == "size_only" and feature_set != sets[0]:
                        continue
                    yield seed, feature_set, name


def run(
    train: Dataset,
    models: list[str],
    test: Dataset | None = None,
    context_rows: int = 5000,
    test_rows: int = 5000,
    repeats: int = 3,
    feature_sets: list[str] | None = None,
    context_feature_sets: list[str] | None = None,
    out_dir: Path | None = None,
    resume: bool = False,
) -> pd.DataFrame:
    """Give one row for each feature set, model, budget and repeat."""
    unknown = set(models) - set(REGISTRY)
    if unknown:
        raise ValueError(f"Unknown models: {', '.join(sorted(unknown))}")
    feature_sets = feature_sets or ["base"]
    context_feature_sets = context_feature_sets or feature_sets
    records, done = [], set()
    if out_dir:
        (out_dir / "predictions").mkdir(parents=True, exist_ok=True)
        config = {
            "train": train.month,
            "test": test.month if test else None,
            "carriers": len(train.y),
            "context_rows": context_rows,
            "test_rows": test_rows,
        }
        path, config_path = out_dir / "results.csv", out_dir / "config.json"
        if resume and path.exists():
            if json.loads(config_path.read_text()) != config:
                raise ValueError("Cannot continue: the saved run has a different configuration.")
            records = pd.read_csv(path).to_dict("records")
            done = {(r["seed"], r["features"], r["model"], r["budget"]) for r in records}
        config_path.write_text(json.dumps(config))

    splits: dict[int, tuple] = {}
    for seed, feature_set, name in _plan(models, feature_sets, context_feature_sets, repeats):
        if seed not in splits:
            X_train, y_train, X_test, y_test = split(train, test, test_rows, seed)
            context = _sample(X_train, y_train, context_rows, seed)
            splits[seed] = (X_train, y_train, X_test, y_test, context)
        X_train, y_train, X_test, y_test, context = splits[seed]
        budgets = {"same_context": context}
        if name not in CONTEXT_ONLY and len(y_train) > len(context[1]):
            budgets["all_rows"] = (X_train, y_train)
        for budget, (X_fit, y_fit) in budgets.items():
            if (seed, feature_set, name, budget) in done:
                continue
            fit_view, test_view = engineering.apply(feature_set, X_fit, X_test, train.base_columns)
            if name == "size_only":
                fit_view, test_view = X_fit[["vehicle_count"]], X_test[["vehicle_count"]]
            started = time.perf_counter()
            p = REGISTRY[name](seed).fit(fit_view, y_fit).predict_pd(test_view)
            seconds = time.perf_counter() - started
            records.append(
                {
                    "features": feature_set,
                    "model": name,
                    "budget": budget,
                    "seed": seed,
                    "n_features": fit_view.shape[1],
                    "train_rows": len(y_fit),
                    "test_rows": len(y_test),
                    "base_rate": float(np.mean(y_test)),
                    **evaluate(y_test, p, X_test["vehicle_count"]),
                    "seconds": seconds,
                }
            )
            print(
                f"seed {seed} {feature_set:8s} {name:10s} {budget:12s} "
                f"auc={records[-1]['roc_auc']:.4f} "
                f"within_band={records[-1]['within_band_auc']:.4f} {seconds:.1f}s",
                flush=True,
            )
            if out_dir:
                np.savez_compressed(
                    out_dir / "predictions" / f"{seed}_{feature_set}_{name}_{budget}.npz",
                    p=np.asarray(p, dtype=np.float32),
                    y=np.asarray(y_test, dtype=np.int8),
                    fleet=X_test["vehicle_count"].to_numpy(np.float32),
                )
                pd.DataFrame(records).to_csv(out_dir / "results.csv", index=False)
    return pd.DataFrame(records)


def paired_difference(
    out_dir: Path, first: str, second: str, repeats: int, draws: int = 500
) -> dict[str, tuple[float, float, float]]:
    """Bootstrap ``first`` minus ``second`` on the same test carriers. Use the mean of all seeds.

    A key is ``features_model_budget``. The result is (estimate, low, high) with a 95% interval. The
    interval shows the effect of the test carriers, not of the training rows.
    """
    pairs = []
    for seed in range(repeats):
        a, b = (out_dir / "predictions" / f"{seed}_{key}.npz" for key in (first, second))
        if a.exists() and b.exists():
            pairs.append((np.load(a), np.load(b)))
    if not pairs:
        return {}
    metrics = {
        "roc_auc": lambda y, p, f: roc_auc_score(y, p),
        "within_band_auc": within_band_auc,
    }
    out = {}
    for name, metric in metrics.items():
        rng = np.random.default_rng(0)
        samples = np.zeros(draws)
        point = 0.0
        for a, b in pairs:
            y, fleet = a["y"], a["fleet"]
            pa, pb = a["p"], b["p"]
            point += metric(y, pa, fleet) - metric(y, pb, fleet)
            for d in range(draws):
                i = rng.integers(0, len(y), len(y))
                samples[d] += metric(y[i], pa[i], fleet[i]) - metric(y[i], pb[i], fleet[i])
        low, high = np.percentile(samples / len(pairs), [2.5, 97.5])
        out[name] = (float(point / len(pairs)), float(low), float(high))
    return out


def write_comparisons(out_dir: Path, repeats: int) -> None:
    """Paired intervals for two questions. Is LimiX better? Do the new features help?"""
    pairs = [
        (f"{features}_limix_same_context", f"{features}_{rival}_{budget}")
        for features in ("base", "all")
        for rival in ("lightgbm", "xgboost", "logistic")
        for budget in ("same_context", "all_rows")
    ]
    pairs += [
        (f"all_{model}_same_context", f"base_{model}_same_context")
        for model in ("limix", "lightgbm", "xgboost", "logistic")
    ]
    lines = [
        "# Paired differences (first minus second) with 95% bootstrap intervals",
        "",
        "The name of a run is features_model_budget.",
        "",
        "| first | second | roc_auc | within_band_auc |",
        "|---|---|---|---|",
    ]
    for first, second in pairs:
        result = paired_difference(out_dir, first, second, repeats)
        if result:
            cells = [f"{v[0]:+.4f} ({v[1]:+.4f} to {v[2]:+.4f})" for v in result.values()]
            lines.append(f"| {first} | {second} | {cells[0]} | {cells[1]} |")
    (out_dir / "comparisons.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def summarize(results: pd.DataFrame) -> pd.DataFrame:
    return (
        results.drop(columns="seed")
        .groupby(["features", "model", "budget"], sort=False)
        .mean(numeric_only=True)
        .reset_index()
        .sort_values(["budget", "within_band_auc"], ascending=[True, False])
    )


def save(results: pd.DataFrame, out_dir: Path, header: str) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    results.to_csv(out_dir / "results.csv", index=False)
    summary = summarize(results)
    summary.to_csv(out_dir / "summary.csv", index=False)
    columns = [
        "budget",
        "features",
        "model",
        "n_features",
        "train_rows",
        "roc_auc",
        "within_band_auc",
        "pr_auc",
        "lift_top_decile",
        "brier",
        "seconds",
    ]
    lines = [header, "", "| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    for row in summary[columns].itertuples(index=False):
        lines.append(
            f"| {row.budget} | {row.features} | {row.model} | {row.n_features:.0f} | "
            f"{row.train_rows:.0f} | {row.roc_auc:.4f} | {row.within_band_auc:.4f} | "
            f"{row.pr_auc:.4f} | {row.lift_top_decile:.2f} | {row.brier:.4f} | "
            f"{row.seconds:.1f} |"
        )
    (out_dir / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
