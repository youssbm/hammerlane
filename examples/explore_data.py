"""Look at the feature table: which carriers crash, and why the fleet size is important.

Run this from the repository root. It uses the included data, so there is no download:

    python examples/explore_data.py

LightGBM is necessary: install the ``trees`` extra. The output shows totals only. It never shows
one carrier.
"""

from pathlib import Path

import pandas as pd

from hammerlane import benchmark
from hammerlane.features import build_dataset
from hammerlane.metrics import FLEET_BANDS

data = build_dataset("2020-09", Path("data/raw"))
X, y = data.X, data.y

print(f"\n{len(y):,} carriers, {X.shape[1]} columns, snapshot {data.as_of}")
print("The benchmark adds the 13 peer features later. It fits them on training rows only.")
print(f"Label: a recordable crash from {data.label_start} to {data.label_end}: {y.mean():.1%}")


def crash_rate(groups: pd.Series, title: str) -> None:
    table = y.groupby(groups, observed=True).agg(["size", "mean"])
    print(f"\n{title}")
    for label, row in table.iterrows():
        print(f"  {label:>10s}  {row['size']:>7,.0f} carriers  {row['mean']:6.1%} crashed")


edges = [-1] + [high for _, high in FLEET_BANDS]
sizes = ["0-1", "2-5", "6-20", "21-100", "over 100"]
crash_rate(pd.cut(X["vehicle_count"], edges, labels=sizes), "By fleet size")

crash_rate(
    pd.cut(X["crashes_last_12_months"], [-1, 0, 1, 2, float("inf")], labels=["0", "1", "2", "3+"]),
    "By crashes in the last year",
)

print("\nTwo quick models, one random split (5,000 test carriers)")
results = benchmark.run(data, ["size_only", "lightgbm"], repeats=1, feature_sets=["all"])
print()
print(results[["model", "budget", "roc_auc", "within_band_auc"]].to_string(index=False))
