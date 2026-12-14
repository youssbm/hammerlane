"""Which feature block is useful? Classic models, all carriers, paired intervals.

A model predicts each carrier one time, and it did not learn from that carrier (5 folds). The peer
statistics come from the training folds only. The intervals come from a bootstrap of the carriers.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold

from hammerlane import engineering
from hammerlane.features import Dataset
from hammerlane.metrics import within_band_auc
from hammerlane.models import REGISTRY

METRICS = {
    "roc_auc": lambda y, p, f: roc_auc_score(y, p),
    "within_band_auc": within_band_auc,
    "pr_auc": lambda y, p, f: average_precision_score(y, p),
}


def out_of_fold(data: Dataset, model: str, feature_set: str, folds: int = 5) -> np.ndarray:
    p = np.zeros(len(data.y))
    splitter = StratifiedKFold(folds, shuffle=True, random_state=0)
    for fit_index, test_index in splitter.split(data.X, data.y):
        X_fit, X_test = engineering.apply(
            feature_set, data.X.iloc[fit_index], data.X.iloc[test_index], data.base_columns
        )
        fitted = REGISTRY[model](0).fit(X_fit, data.y.iloc[fit_index])
        p[test_index] = fitted.predict_pd(X_test)
    return p


def run(data: Dataset, models: list[str], out_dir: Path, draws: int = 300) -> pd.DataFrame:
    y, fleet = data.y.to_numpy(), data.fleet.to_numpy()
    rng = np.random.default_rng(0)
    samples = [rng.integers(0, len(y), len(y)) for _ in range(draws)]
    records = []
    for model in models:
        reference = out_of_fold(data, model, "base")
        for feature_set in engineering.FEATURE_SETS:
            p = reference if feature_set == "base" else out_of_fold(data, model, feature_set)
            row = {"model": model, "features": feature_set}
            for name, metric in METRICS.items():
                row[name] = metric(y, p, fleet)
                if feature_set == "base":
                    continue
                deltas = [
                    metric(y[i], p[i], fleet[i]) - metric(y[i], reference[i], fleet[i])
                    for i in samples
                ]
                row[f"{name}_delta"] = row[name] - metric(y, reference, fleet)
                row[f"{name}_low"], row[f"{name}_high"] = np.percentile(deltas, [2.5, 97.5])
            records.append(row)
            print(
                f"{model:9s} {feature_set:8s} auc={row['roc_auc']:.4f} "
                f"within_band={row['within_band_auc']:.4f}",
                flush=True,
            )
    results = pd.DataFrame(records)
    out_dir.mkdir(parents=True, exist_ok=True)
    results.to_csv(out_dir / "ablation.csv", index=False)
    (out_dir / "ablation.md").write_text(_markdown(results, len(y)), encoding="utf-8")
    return results


def _markdown(results: pd.DataFrame, carriers: int) -> str:
    def change(row, name):
        if row["features"] == "base":
            return "-"
        low, high = row[f"{name}_low"], row[f"{name}_high"]
        return f"{row[f'{name}_delta']:+.4f} ({low:+.4f} to {high:+.4f})"

    lines = [
        "# Effect of each feature block",
        "",
        f"{carriers} carriers, with 5-fold predictions. Each change is a comparison with `base`, "
        "with a 95% bootstrap interval.",
        "",
        "| model | features | roc_auc | change | within_band_auc | change |",
        "|---|---|---|---|---|---|",
    ]
    for _, row in results.iterrows():
        lines.append(
            f"| {row['model']} | {row['features']} | {row['roc_auc']:.4f} | "
            f"{change(row, 'roc_auc')} | {row['within_band_auc']:.4f} | "
            f"{change(row, 'within_band_auc')} |"
        )
    return "\n".join(lines) + "\n"
