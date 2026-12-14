"""Engineered features. Each feature has one declaration.

There are three feature blocks. They come from published work, and they were set before any test:

* ``rates``: ratios to the fleet size, and flags. There is no fit step.
* ``history``: a longer crash record, with weights for severity and age. There is no fit step.
* ``peers``: values adjusted to, or compared with, fleets of a similar size. The fit step uses
  training rows only.

Sources: GAO-14-114 (crash history, size and violation rates), the FMCSA Safety Measurement System
method (time and severity weights) and Buhlmann-Straub credibility from actuarial practice.
"""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass

import numpy as np
import pandas as pd

from hammerlane.metrics import FLEET_BANDS


@dataclass(frozen=True)
class FeatureSpec:
    name: str
    block: str
    formula: str
    meaning: str


# Each safety category, and the inspection count that is its denominator.
SAFETY_CATEGORIES = {
    "unsafe_driving": "inspection_count",
    "driving_hours": "driver_inspection_count",
    "driver_fitness": "driver_inspection_count",
    "drugs_alcohol": "driver_inspection_count",
    "vehicle_maintenance": "vehicle_inspection_count",
}
# What each safety category includes.
CATEGORY_TOPICS = {
    "unsafe_driving": "unsafe driving",
    "driving_hours": "hours of service",
    "driver_fitness": "driver fitness",
    "drugs_alcohol": "drugs or alcohol",
    "vehicle_maintenance": "vehicle maintenance",
}
CATEGORY_EXAMPLES = {
    "unsafe_driving": "high speed or telephone use",
    "driving_hours": "too many hours or incorrect logbooks",
    "driver_fitness": "license or medical certificate problems",
    "drugs_alcohol": "possession or use",
    "vehicle_maintenance": "brakes, lights, tires or load",
}
SHRINK_INSPECTIONS = 10.0
HISTORY_YEARS = 5
MAX_MILES_PER_VEHICLE = 500_000


def _rate(name: str, formula: str, meaning: str) -> FeatureSpec:
    return FeatureSpec(name, "rates", formula, meaning)


def _history(name: str, formula: str, meaning: str) -> FeatureSpec:
    return FeatureSpec(name, "history", formula, meaning)


def _peer(name: str, formula: str, meaning: str) -> FeatureSpec:
    return FeatureSpec(name, "peers", formula, meaning)


SPECS: tuple[FeatureSpec, ...] = (
    _rate(
        "annual_miles_per_vehicle",
        "annual_miles / vehicle_count. Empty if there is no value or it is more than 500,000",
        "The miles that each vehicle moves in one year.",
    ),
    _rate(
        "is_mileage_missing",
        "1 if there is no mileage value",
        "The carrier did not give its mileage.",
    ),
    _rate(
        "drivers_per_vehicle",
        "driver_count / vehicle_count",
        "A high value shows that drivers share vehicles.",
    ),
    _rate(
        "inspections_per_vehicle",
        "inspection_count / vehicle_count",
        "Inspections for each vehicle. A vehicle that is on the road more gets more inspections.",
    ),
    _rate(
        "driver_out_of_service_rate",
        "driver_out_of_service_inspection_count / driver_inspection_count",
        "The fraction of driver inspections that put the driver out of service.",
    ),
    _rate(
        "vehicle_out_of_service_rate",
        "vehicle_out_of_service_inspection_count / vehicle_inspection_count",
        "The fraction of vehicle inspections that put the vehicle out of service.",
    ),
    *[
        _rate(
            f"{category}_violation_rate",
            f"{category}_violation_inspection_count / {denominator}",
            f"The fraction of inspections that found a violation of {CATEGORY_TOPICS[category]} "
            "rules.",
        )
        for category, denominator in SAFETY_CATEGORIES.items()
    ],
    _rate(
        "unsafe_driving_violation_inspections_per_vehicle",
        "unsafe_driving_violation_inspection_count / vehicle_count",
        "Inspections with an unsafe driving violation, for each vehicle.",
    ),
    _rate(
        "violated_category_count",
        "number of the 5 safety categories with a violation",
        "A high value shows that the problems are in many areas.",
    ),
    _rate(
        "serious_violation_category_count",
        "sum of the 5 has_serious_..._violation features",
        "Categories where an investigation in the last 12 months found a serious violation.",
    ),
    _rate(
        "is_new_carrier",
        "1 if registration_age_years < 1.5",
        "The carrier is new and has a short record.",
    ),
    _rate(
        "is_registration_form_old",
        "1 if days_since_form_update > 730 or empty",
        "The registration form is more than two years old. Its data can be incorrect.",
    ),
    _history(
        "crashes_0_to_6_months_ago",
        "recordable crashes 0 to 6 months before the snapshot",
        "Very recent crashes.",
    ),
    _history(
        "crashes_6_to_12_months_ago",
        "recordable crashes 6 to 12 months before the snapshot",
        "Other crashes in the last year.",
    ),
    _history(
        "crashes_12_to_24_months_ago",
        "recordable crashes 12 to 24 months before the snapshot",
        "Crashes in the year before the last year.",
    ),
    _history(
        "crashes_24_to_60_months_ago",
        "recordable crashes 24 to 60 months before the snapshot",
        "Older crashes. They show if the problem continues for a long time.",
    ),
    _history(
        "days_since_last_crash",
        "days since the last crash, with a maximum of 5 years",
        "The time without a crash.",
    ),
    _history(
        "fatal_crashes_last_24_months",
        "crashes with a death, 24 months",
        "Crashes that caused a death.",
    ),
    _history(
        "injury_crashes_last_24_months",
        "crashes with an injury, 24 months",
        "Crashes that caused an injury.",
    ),
    _history(
        "weighted_crash_score",
        "sum of (time weight x severity), 24 months. Time weight: 3 (0 to 6 months), 2 (6 to 12), "
        "1 (12 to 24). Severity: 1 for a tow-away, 2 for an injury or a death, plus 1 if "
        "hazardous material was released",
        "One score. Recent crashes and severe crashes have more weight.",
    ),
    _history(
        "crashes_per_vehicle_last_24_months",
        "crashes in 24 months / vehicle_count",
        "Crashes compared with the fleet size.",
    ),
    _history(
        "weighted_crash_score_per_vehicle",
        "weighted_crash_score / vehicle_count",
        "The weighted score compared with the fleet size.",
    ),
    _peer(
        "adjusted_crash_rate_per_vehicle",
        "(crashes in 24 months + k x peer rate) / (vehicle years + k), "
        "vehicle years = 2 x vehicle_count",
        "Crashes for each vehicle in one year. With little data, the value moves toward the peer "
        "rate.",
    ),
    _peer(
        "expected_crashes_per_year",
        "adjusted_crash_rate_per_vehicle x vehicle_count",
        "The crashes in one year that the record predicts.",
    ),
    _peer(
        "crash_rate_ratio_to_peers",
        "adjusted_crash_rate_per_vehicle / peer rate",
        "A value of more than 1 is worse than fleets of a similar size.",
    ),
    *[
        _peer(
            f"{category}_adjusted_violation_rate",
            f"({category}_violation_inspection_count + 10 x peer rate) / ({denominator} + 10)",
            f"{category}_violation_rate, made more stable for carriers with few inspections.",
        )
        for category, denominator in SAFETY_CATEGORIES.items()
    ],
    *[
        _peer(
            f"{category}_peer_percentile",
            f"fraction of similar fleets with {category}_severity_score less than or equal to "
            "this value",
            f"The position among similar fleets for {CATEGORY_TOPICS[category]}. Higher is worse. "
            "Many carriers have zero, so a carrier with no violation can get a high value.",
        )
        for category in SAFETY_CATEGORIES
    ],
)


def names(block: str) -> list[str]:
    return [s.name for s in SPECS if s.block == block]


def _ratio(top: pd.Series, bottom: pd.Series) -> pd.Series:
    return (top / bottom.where(bottom > 0)).astype(float)


def rate_features(X: pd.DataFrame) -> pd.DataFrame:
    vehicles = X["vehicle_count"].clip(lower=1)
    miles = X["annual_miles"].where(X["annual_miles"] > 0)
    out = {
        "annual_miles_per_vehicle": (miles / vehicles).where(
            miles / vehicles <= MAX_MILES_PER_VEHICLE
        ),
        "is_mileage_missing": miles.isna().astype(float),
        "drivers_per_vehicle": X["driver_count"] / vehicles,
        "inspections_per_vehicle": X["inspection_count"] / vehicles,
        "driver_out_of_service_rate": _ratio(
            X["driver_out_of_service_inspection_count"], X["driver_inspection_count"]
        ).fillna(0),
        "vehicle_out_of_service_rate": _ratio(
            X["vehicle_out_of_service_inspection_count"], X["vehicle_inspection_count"]
        ).fillna(0),
    }
    for category, denominator in SAFETY_CATEGORIES.items():
        out[f"{category}_violation_rate"] = _ratio(
            X[f"{category}_violation_inspection_count"], X[denominator]
        ).fillna(0)
    out["unsafe_driving_violation_inspections_per_vehicle"] = (
        X["unsafe_driving_violation_inspection_count"] / vehicles
    )
    out["violated_category_count"] = sum(
        (X[f"{c}_violation_inspection_count"] > 0).astype(float) for c in SAFETY_CATEGORIES
    )
    out["serious_violation_category_count"] = sum(
        X[f"has_serious_{c}_violation"] for c in SAFETY_CATEGORIES
    )
    out["is_new_carrier"] = (X["registration_age_years"] < 1.5).astype(float)
    out["is_registration_form_old"] = (~(X["days_since_form_update"] <= 730)).astype(float)
    return pd.DataFrame(out, index=X.index)[names("rates")]


def history_features(
    records: pd.DataFrame, as_of: dt.date, vehicle_count: pd.Series
) -> pd.DataFrame:
    """Summarize the crash records that were on file on the snapshot date.

    ``records`` has one row for each carrier and crash report.
    """
    index = vehicle_count.index
    vehicles = vehicle_count.clip(lower=1)
    r = records[records["dot_number"].isin(index)].copy()
    age = (pd.Timestamp(as_of) - r["date"]).dt.days
    r = r[(age >= 0) & (age <= 365 * HISTORY_YEARS + 1)]
    age = age.loc[r.index]
    recent = age <= 730
    time_weight = np.select([age <= 182, age <= 365, age <= 730], [3, 2, 1], 0)
    severe = (r["fatalities"] > 0) | (r["injuries"] > 0)
    severity = np.where(severe, 2, 1) + r["hazmat"].astype(int)
    r = r.assign(
        crashes_0_to_6_months_ago=(age <= 182).astype(float),
        crashes_6_to_12_months_ago=((age > 182) & (age <= 365)).astype(float),
        crashes_12_to_24_months_ago=((age > 365) & (age <= 730)).astype(float),
        crashes_24_to_60_months_ago=(age > 730).astype(float),
        fatal_crashes_last_24_months=(recent & (r["fatalities"] > 0)).astype(float),
        injury_crashes_last_24_months=(recent & (r["injuries"] > 0)).astype(float),
        weighted_crash_score=(time_weight * severity).astype(float),
        age=age,
    )
    summed = [
        "crashes_0_to_6_months_ago",
        "crashes_6_to_12_months_ago",
        "crashes_12_to_24_months_ago",
        "crashes_24_to_60_months_ago",
        "fatal_crashes_last_24_months",
        "injury_crashes_last_24_months",
        "weighted_crash_score",
    ]
    grouped = r.groupby("dot_number")
    out = grouped[summed].sum().reindex(index).fillna(0)
    out["days_since_last_crash"] = grouped["age"].min().reindex(index).fillna(365 * HISTORY_YEARS)
    out["crashes_per_vehicle_last_24_months"] = _last_24_months(out) / vehicles
    out["weighted_crash_score_per_vehicle"] = out["weighted_crash_score"] / vehicles
    return out[names("history")]


def _last_24_months(X: pd.DataFrame) -> pd.Series:
    return (
        X["crashes_0_to_6_months_ago"]
        + X["crashes_6_to_12_months_ago"]
        + X["crashes_12_to_24_months_ago"]
    )


def _bands(vehicle_count: pd.Series) -> np.ndarray:
    lows = np.array([low for low, _ in FLEET_BANDS])
    return np.searchsorted(lows, vehicle_count.to_numpy(), side="right") - 1


def buhlmann_straub(claims: np.ndarray, exposure: np.ndarray) -> tuple[float, float]:
    """Return (collective rate, k). k is infinite if the carriers show no real spread."""
    total = exposure.sum()
    mean = claims.sum() / total
    rate = claims / exposure
    spread = (exposure * (rate - mean) ** 2).sum() - (len(claims) - 1) * mean
    scale = total - (exposure**2).sum() / total
    between = spread / scale if scale > 0 else 0.0
    return float(mean), float(mean / between) if between > 0 and mean > 0 else np.inf


class PeerFeatures:
    """Features compared with peers. ``fit`` reads training rows only and reads no labels."""

    def fit(self, X: pd.DataFrame) -> PeerFeatures:
        band = _bands(X["vehicle_count"])
        self.bands_: dict[int, dict] = {}
        for b in range(len(FLEET_BANDS)):
            rows = X[band == b]
            if rows.empty:
                rows = X
            claims, exposure = self._claims(rows)
            mean, k = buhlmann_straub(claims, exposure)
            stats = {"rate": mean, "k": k}
            for category, denominator in SAFETY_CATEGORIES.items():
                stats[f"{category}_prior"] = float(
                    rows[f"{category}_violation_inspection_count"].sum()
                    / max(rows[denominator].sum(), 1)
                )
                stats[f"{category}_sorted"] = np.sort(
                    rows[f"{category}_severity_score"].fillna(0).to_numpy()
                )
            self.bands_[b] = stats
        return self

    @staticmethod
    def _claims(X: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
        exposure = 2.0 * X["vehicle_count"].clip(lower=1)
        return _last_24_months(X).to_numpy(float), exposure.to_numpy(float)

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        out = pd.DataFrame(0.0, index=X.index, columns=names("peers"))
        band = _bands(X["vehicle_count"])
        claims, exposure = self._claims(X)
        for b, stats in self.bands_.items():
            mask = band == b
            if not mask.any():
                continue
            rows, mean, k = X[mask], stats["rate"], stats["k"]
            rate = (
                np.full(mask.sum(), mean)
                if np.isinf(k)
                else (claims[mask] + k * mean) / (exposure[mask] + k)
            )
            out.loc[mask, "adjusted_crash_rate_per_vehicle"] = rate
            out.loc[mask, "expected_crashes_per_year"] = rate * rows["vehicle_count"].clip(lower=1)
            out.loc[mask, "crash_rate_ratio_to_peers"] = rate / mean if mean > 0 else 1.0
            for category, denominator in SAFETY_CATEGORIES.items():
                out.loc[mask, f"{category}_adjusted_violation_rate"] = (
                    rows[f"{category}_violation_inspection_count"]
                    + SHRINK_INSPECTIONS * stats[f"{category}_prior"]
                ) / (rows[denominator] + SHRINK_INSPECTIONS)
                ranked = stats[f"{category}_sorted"]
                out.loc[mask, f"{category}_peer_percentile"] = np.searchsorted(
                    ranked, rows[f"{category}_severity_score"].fillna(0), side="right"
                ) / len(ranked)
        return out


FEATURE_SETS = {
    "base": (),
    "rates": ("rates",),
    "history": ("history",),
    "peers": ("peers",),
    "all": ("rates", "history", "peers"),
}


def apply(
    feature_set: str, X_fit: pd.DataFrame, X_test: pd.DataFrame, base: list[str]
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Select the columns of a feature set. The peer statistics come from ``X_fit`` only."""
    blocks = FEATURE_SETS[feature_set]
    columns = list(base)
    for block in blocks:
        if block != "peers":
            columns += names(block)
    fit_out, test_out = X_fit[columns], X_test[columns]
    if "peers" in blocks:
        peers = PeerFeatures().fit(X_fit)
        fit_out = fit_out.join(peers.transform(X_fit))
        test_out = test_out.join(peers.transform(X_test))
    return fit_out, test_out
