"""Look at the modelling table: who crashes, and why fleet size is the trap.

Run from the repository root. Uses the included data, so nothing is downloaded:

    python examples/explore_data.py

Needs the ``trees`` extra for LightGBM. Prints aggregates only, never a single carrier.
"""

from pathlib import Path

import pandas as pd

from hammerlane import benchmark
from hammerlane.features import build_dataset
from hammerlane.metrics import FLEET_BANDS

data = build_dataset("2020-09", Path("data/raw"))
X, y = data.X, data.y

print(f"\n{len(y):,} carriers, {X.shape[1]} columns, snapshot {data.as_of}")
print("The 13 peer features are added later, fitted on training rows only.")
print(f"Label: any recordable crash from {data.label_start} to {data.label_end}: {y.mean():.1%}")


def crash_rate(groups: pd.Series, title: str) -> None:
    table = y.groupby(groups, observed=True).agg(["size", "mean"])
    print(f"\n{title}")
    for label, row in table.iterrows():
        print(f"  {label:>10s}  {row['size']:>7,.0f} carriers  {row['mean']:6.1%} crashed")


edges = [-1] + [high for _, high in FLEET_BANDS]
sizes = ["0-1", "2-5", "6-20", "21-100", "over 100"]
crash_rate(pd.cut(X["power_units"], edges, labels=sizes), "By fleet size")

crash_rate(
    pd.cut(X["prior_crashes"], [-1, 0, 1, 2, float("inf")], labels=["0", "1", "2", "3+"]),
    "By crashes in the year before",
)

print("\nTwo quick models, one random split (5,000 test carriers)")
results = benchmark.run(data, ["size_only", "lightgbm"], repeats=1, feature_sets=["all"])
print()
print(results[["model", "budget", "roc_auc", "within_band_auc"]].to_string(index=False))
