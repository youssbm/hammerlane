"""Calculate the change of each score from the same year to the next year.

The script reads the saved predictions of the two tests. It writes
benchmarks/results/time_split/change.md. The two tests use different carriers, so the bootstrap
samples each test separately. You can run it from any folder:

    python scripts/compare_time_split.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
from sklearn.metrics import roc_auc_score

from hammerlane.metrics import within_band_auc

RESULTS = Path(__file__).resolve().parents[1] / "benchmarks" / "results"
SAME, NEXT = RESULTS / "predictions", RESULTS / "time_split" / "predictions"
RUNS = [
    ("LimiX-2", 5000, "all_limix_same_context"),
    ("XGBoost", 5000, "all_xgboost_same_context"),
    ("LightGBM", 5000, "all_lightgbm_same_context"),
    ("Logistic regression", 5000, "all_logistic_same_context"),
    ("XGBoost", None, "all_xgboost_all_rows"),
    ("LightGBM", None, "all_lightgbm_all_rows"),
    ("Logistic regression", None, "all_logistic_all_rows"),
    ("Fleet size only", 5000, "base_size_only_same_context"),
]
METRICS = {
    "AUC": lambda y, p, f: roc_auc_score(y, p),
    "AUC within fleet size": within_band_auc,
}
SEEDS, DRAWS = 3, 1000


def score_and_samples(folder: Path, key: str, metric, rng):
    """The mean score of the seeds, and bootstrap samples of that mean."""
    runs = [np.load(folder / f"{seed}_{key}.npz") for seed in range(SEEDS)]
    point = np.mean([metric(r["y"], r["p"], r["fleet"]) for r in runs])
    draws = np.zeros(DRAWS)
    for r in runs:
        y, p, fleet = r["y"], r["p"], r["fleet"]
        for d in range(DRAWS):
            i = rng.integers(0, len(y), len(y))
            draws[d] += metric(y[i], p[i], fleet[i])
    return float(point), draws / SEEDS


def main():
    lines = [
        "# Same year compared with next year",
        "",
        "All models use all 68 features, but the fleet size model uses one. The same-year test is a",
        "random split of September 2020. The next-year test trains on September 2020 and tests on",
        "October 2021. Change is the next-year score minus the same-year score, with a 95% bootstrap",
        "interval. If an interval includes zero, chance can explain the change.",
        "",
        "LimiX-2 and the 5,000-row models learn from 5,000 rows. In the other rows, the models",
        "learn from all other carriers: 29,212 for the same year and 34,212 for the next year.",
    ]
    for name, metric in METRICS.items():
        lines += [
            "",
            f"## {name}",
            "",
            "| Model | Training rows | Same year | Next year | Change |",
        ]
        lines.append("|---|---|---:|---:|---|")
        for model, rows, key in RUNS:
            rng = np.random.default_rng(0)
            same, same_draws = score_and_samples(SAME, key, metric, rng)
            later, later_draws = score_and_samples(NEXT, key, metric, rng)
            low, high = np.percentile(later_draws - same_draws, [2.5, 97.5])
            lines.append(
                f"| {model} | {f'{rows:,}' if rows else 'all'} | {same:.4f} | {later:.4f} | "
                f"{later - same:+.4f} ({low:+.4f} to {high:+.4f}) |"
            )
    out = RESULTS / "time_split" / "change.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
