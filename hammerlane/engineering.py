"""Engineered features, each declared once.

Three blocks, chosen from published work before any of them was tested:

* ``rates``   - exposure-normalised ratios and flags. No fitting.
* ``history`` - a longer, severity- and recency-weighted crash record. No fitting.
* ``peers``   - credibility-shrunk rates and peer percentiles. Fitted on training rows only.

Sources: GAO-14-114 (crash history, size and violation rates), FMCSA's Safety Measurement System
methodology (time and severity weights) and Buhlmann-Straub credibility from actuarial practice.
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


# Which inspection count each safety category is measured against.
BASICS = {
    "unsafe_driv": "insp_total",
    "hos_driv": "driver_insp_total",
    "driv_fit": "driver_insp_total",
    "contr_subst": "driver_insp_total",
    "veh_maint": "vehicle_insp_total",
}
SHRINK_INSPECTIONS = 10.0
HISTORY_YEARS = 5
MAX_MILES_PER_UNIT = 500_000

# What each safety category covers, in plain words.
BASIC_TOPICS = {
    "unsafe_driv": "unsafe driving, such as speeding or phone use",
    "hos_driv": "hours of service: driving too long or faulty logbooks",
    "driv_fit": "driver fitness: licence and medical certificate problems",
    "contr_subst": "drugs or alcohol",
    "veh_maint": "vehicle maintenance: brakes, lights, tyres and load",
}


def _rate(name: str, formula: str, meaning: str) -> FeatureSpec:
    return FeatureSpec(name, "rates", formula, meaning)


def _history(name: str, formula: str, meaning: str) -> FeatureSpec:
    return FeatureSpec(name, "history", formula, meaning)


def _peer(name: str, formula: str, meaning: str) -> FeatureSpec:
    return FeatureSpec(name, "peers", formula, meaning)


SPECS: tuple[FeatureSpec, ...] = (
    _rate(
        "miles_per_unit",
        "mileage / power_units; empty if not reported or over 500,000",
        "Miles driven per truck: how hard each vehicle works.",
    ),
    _rate("mileage_missing", "1 if no mileage is reported", "The carrier left mileage blank."),
    _rate(
        "drivers_per_unit",
        "drivers / power_units",
        "Drivers per truck: whether vehicles are shared between drivers.",
    ),
    _rate(
        "inspections_per_unit",
        "insp_total / power_units",
        "How often each truck is inspected. Partly reflects how much it is on the road.",
    ),
    _rate(
        "driver_oos_rate",
        "driver_oos_insp_total / driver_insp_total",
        "Share of driver inspections that took the driver off the road.",
    ),
    _rate(
        "vehicle_oos_rate",
        "vehicle_oos_insp_total / vehicle_insp_total",
        "Share of vehicle inspections that took the vehicle off the road.",
    ),
    *[
        _rate(
            f"{b}_rate",
            f"{b}_insp_w_viol / {den}",
            f"Share of inspections that found a violation: {BASIC_TOPICS[b]}.",
        )
        for b, den in BASICS.items()
    ],
    _rate(
        "unsafe_driv_per_unit",
        "unsafe_driv_insp_w_viol / power_units",
        "Unsafe-driving findings relative to fleet size.",
    ),
    _rate(
        "basics_violated",
        "number of the 5 categories with a violation",
        "How widespread the problems are.",
    ),
    _rate(
        "acute_flags",
        "sum of the 5 *_ac flags",
        "Serious findings from an investigation in the previous 12 months.",
    ),
    _rate(
        "new_carrier",
        "1 if years_registered < 1.5",
        "A young operator with little history.",
    ),
    _rate(
        "stale_census",
        "1 if days_since_update > 730 or missing",
        "Registration form not updated within two years, so its details may be out of date.",
    ),
    _history(
        "crashes_0_6m",
        "recordable crashes 0-6 months before the snapshot",
        "Very recent crashes.",
    ),
    _history("crashes_6_12m", "recordable crashes 6-12 months before", "Crashes within the year."),
    _history(
        "crashes_12_24m", "recordable crashes 12-24 months before", "Crashes in the year before."
    ),
    _history(
        "crashes_24_60m",
        "recordable crashes 24-60 months before",
        "The longer record: is this a lasting pattern?",
    ),
    _history(
        "days_since_crash",
        "days since the last crash, capped at 5 years",
        "How long the carrier has gone without a crash.",
    ),
    _history("fatal_crashes_24m", "crashes with a fatality, 24 months", "The most severe crashes."),
    _history(
        "injury_crashes_24m", "crashes with an injury, 24 months", "Crashes that hurt someone."
    ),
    _history(
        "weighted_crashes",
        "sum of time weight x severity, 24 months. Time: 3 (0-6m), 2 (6-12m), 1 (12-24m). "
        "Severity: 1 tow-away, 2 injury or fatality, +1 hazardous material released",
        "One score in which recent and severe crashes count for more.",
    ),
    _history(
        "crashes_per_unit", "24-month crashes / power_units", "Crashes relative to fleet size."
    ),
    _history(
        "weighted_per_unit",
        "weighted_crashes / power_units",
        "Weighted crashes relative to fleet size.",
    ),
    _peer(
        "credibility_rate",
        "(crashes_24m + k x peer_rate) / (unit_years + k), unit_years = 2 x power_units",
        "Crashes per truck per year, pulled toward similar-sized carriers when data is thin.",
    ),
    _peer(
        "expected_crashes",
        "credibility_rate x power_units",
        "Crashes per year the record alone would suggest.",
    ),
    _peer(
        "rate_vs_peers",
        "credibility_rate / peer_rate",
        "Above 1 is worse than carriers of a similar size.",
    ),
    *[
        _peer(
            f"{b}_shrunk",
            f"({b}_insp_w_viol + 10 x peer rate) / ({den} + 10)",
            f"{b}_rate made steadier for carriers with few inspections.",
        )
        for b, den in BASICS.items()
    ],
    *[
        _peer(
            f"{b}_percentile",
            f"share of similar-sized fleets with {b}_measure at or below this carrier's",
            f"Rank among peers on {BASIC_TOPICS[b].split(':')[0]}. Higher is worse, but ties at "
            "zero are common, so a clean carrier can already score high.",
        )
        for b in BASICS
    ],
)


def names(block: str) -> list[str]:
    return [s.name for s in SPECS if s.block == block]


def _ratio(top: pd.Series, bottom: pd.Series) -> pd.Series:
    return (top / bottom.where(bottom > 0)).astype(float)


def rate_features(X: pd.DataFrame) -> pd.DataFrame:
    units = X["power_units"].clip(lower=1)
    mileage = X["mileage"].where(X["mileage"] > 0)
    out = {
        "miles_per_unit": (mileage / units).where(mileage / units <= MAX_MILES_PER_UNIT),
        "mileage_missing": mileage.isna().astype(float),
        "drivers_per_unit": X["drivers"] / units,
        "inspections_per_unit": X["insp_total"] / units,
        "driver_oos_rate": _ratio(X["driver_oos_insp_total"], X["driver_insp_total"]).fillna(0),
        "vehicle_oos_rate": _ratio(X["vehicle_oos_insp_total"], X["vehicle_insp_total"]).fillna(0),
    }
    for basic, denominator in BASICS.items():
        out[f"{basic}_rate"] = _ratio(X[f"{basic}_insp_w_viol"], X[denominator]).fillna(0)
    out["unsafe_driv_per_unit"] = X["unsafe_driv_insp_w_viol"] / units
    out["basics_violated"] = sum((X[f"{b}_insp_w_viol"] > 0).astype(float) for b in BASICS)
    out["acute_flags"] = sum(X[f"{b}_ac"] for b in BASICS)
    out["new_carrier"] = (X["years_registered"] < 1.5).astype(float)
    out["stale_census"] = (~(X["days_since_update"] <= 730)).astype(float)
    return pd.DataFrame(out, index=X.index)[names("rates")]


def history_features(records: pd.DataFrame, as_of: dt.date, power_units: pd.Series) -> pd.DataFrame:
    """Summarise crash records (one row per carrier and report) known on the snapshot date."""
    index = power_units.index
    units = power_units.clip(lower=1)
    r = records[records["dot_number"].isin(index)].copy()
    age = (pd.Timestamp(as_of) - r["date"]).dt.days
    r = r[(age >= 0) & (age <= 365 * HISTORY_YEARS + 1)]
    age = age.loc[r.index]
    recent = age <= 730
    time_weight = np.select([age <= 182, age <= 365, age <= 730], [3, 2, 1], 0)
    severe = (r["fatalities"] > 0) | (r["injuries"] > 0)
    severity = np.where(severe, 2, 1) + r["hazmat"].astype(int)
    r = r.assign(
        crashes_0_6m=(age <= 182).astype(float),
        crashes_6_12m=((age > 182) & (age <= 365)).astype(float),
        crashes_12_24m=((age > 365) & (age <= 730)).astype(float),
        crashes_24_60m=(age > 730).astype(float),
        fatal_crashes_24m=(recent & (r["fatalities"] > 0)).astype(float),
        injury_crashes_24m=(recent & (r["injuries"] > 0)).astype(float),
        weighted_crashes=(time_weight * severity).astype(float),
        age=age,
    )
    summed = [
        "crashes_0_6m",
        "crashes_6_12m",
        "crashes_12_24m",
        "crashes_24_60m",
        "fatal_crashes_24m",
        "injury_crashes_24m",
        "weighted_crashes",
    ]
    grouped = r.groupby("dot_number")
    out = grouped[summed].sum().reindex(index).fillna(0)
    out["days_since_crash"] = grouped["age"].min().reindex(index).fillna(365 * HISTORY_YEARS)
    last_24m = out["crashes_0_6m"] + out["crashes_6_12m"] + out["crashes_12_24m"]
    out["crashes_per_unit"] = last_24m / units
    out["weighted_per_unit"] = out["weighted_crashes"] / units
    return out[names("history")]


def _bands(power_units: pd.Series) -> np.ndarray:
    lows = np.array([low for low, _ in FLEET_BANDS])
    return np.searchsorted(lows, power_units.to_numpy(), side="right") - 1


def buhlmann_straub(claims: np.ndarray, exposure: np.ndarray) -> tuple[float, float]:
    """Return (collective rate, k). k is infinite when carriers show no real spread."""
    total = exposure.sum()
    mean = claims.sum() / total
    rate = claims / exposure
    spread = (exposure * (rate - mean) ** 2).sum() - (len(claims) - 1) * mean
    scale = total - (exposure**2).sum() / total
    between = spread / scale if scale > 0 else 0.0
    return float(mean), float(mean / between) if between > 0 and mean > 0 else np.inf


class PeerFeatures:
    """Credibility and peer-relative features. ``fit`` sees training rows only and no labels."""

    def fit(self, X: pd.DataFrame) -> PeerFeatures:
        band = _bands(X["power_units"])
        self.bands_: dict[int, dict] = {}
        for b in range(len(FLEET_BANDS)):
            rows = X[band == b]
            if rows.empty:
                rows = X
            claims, exposure = self._claims(rows)
            mean, k = buhlmann_straub(claims, exposure)
            stats = {"rate": mean, "k": k}
            for basic, denominator in BASICS.items():
                stats[f"{basic}_prior"] = float(
                    rows[f"{basic}_insp_w_viol"].sum() / max(rows[denominator].sum(), 1)
                )
                stats[f"{basic}_sorted"] = np.sort(rows[f"{basic}_measure"].fillna(0).to_numpy())
            self.bands_[b] = stats
        return self

    @staticmethod
    def _claims(X: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
        claims = X[["crashes_0_6m", "crashes_6_12m", "crashes_12_24m"]].sum(axis=1)
        exposure = 2.0 * X["power_units"].clip(lower=1)
        return claims.to_numpy(float), exposure.to_numpy(float)

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        out = pd.DataFrame(0.0, index=X.index, columns=names("peers"))
        band = _bands(X["power_units"])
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
            out.loc[mask, "credibility_rate"] = rate
            out.loc[mask, "expected_crashes"] = rate * rows["power_units"].clip(lower=1)
            out.loc[mask, "rate_vs_peers"] = rate / mean if mean > 0 else 1.0
            for basic, denominator in BASICS.items():
                out.loc[mask, f"{basic}_shrunk"] = (
                    rows[f"{basic}_insp_w_viol"] + SHRINK_INSPECTIONS * stats[f"{basic}_prior"]
                ) / (rows[denominator] + SHRINK_INSPECTIONS)
                ranked = stats[f"{basic}_sorted"]
                out.loc[mask, f"{basic}_percentile"] = np.searchsorted(
                    ranked, rows[f"{basic}_measure"].fillna(0), side="right"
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
    """Select the columns of a feature set, fitting peer statistics on ``X_fit`` only."""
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
