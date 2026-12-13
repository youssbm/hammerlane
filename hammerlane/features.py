"""Build the point-in-time modelling table: one row per inspected carrier per snapshot."""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from hammerlane import data, engineering, included
from hammerlane.engineering import BASIC_TOPICS, FeatureSpec

SIZE_FEATURES = ["power_units"]


def _census(name: str, formula: str, meaning: str) -> FeatureSpec:
    return FeatureSpec(name, "census", formula, meaning)


def _safety(name: str, meaning: str) -> FeatureSpec:
    return FeatureSpec(name, "safety", f"safety file `{name.upper()}`", meaning)


# The plain feature set: fields taken from the sources with little or no change.
BASE_SPECS: tuple[FeatureSpec, ...] = (
    _census("power_units", "census `NBR_POWER_UNIT`", "Trucks and buses in the fleet."),
    _census("drivers", "census `DRIVER_TOTAL`", "Drivers the carrier reports."),
    _census(
        "mileage",
        "census `MCS150_MILEAGE`",
        "Miles driven in a year, from the last registration form. May be old or blank.",
    ),
    _census("years_registered", "snapshot date - `ADD_DATE`", "Years in the federal register."),
    _census(
        "days_since_update",
        "snapshot date - `MCS150_DATE`",
        "Days since the carrier last filed its registration form.",
    ),
    _census("interstate", "1 if `CARRIER_OPERATION` is A", "Operates across state lines."),
    _census("hazmat", "1 if `HM_FLAG` is Y", "Carries hazardous material at placard quantities."),
    _census("passenger", "1 if `PC_FLAG` is Y", "Carries passengers."),
    FeatureSpec(
        "prior_crashes",
        "crash",
        "recordable crashes in the 365 days before the snapshot, as on file then",
        "Last year's crash count.",
    ),
    _safety("insp_total", "Roadside inspections in the previous 24 months."),
    _safety("driver_insp_total", "Inspections that examined the driver."),
    _safety("driver_oos_insp_total", "Driver inspections that put the driver out of service."),
    _safety("vehicle_insp_total", "Inspections that examined the vehicle."),
    _safety("vehicle_oos_insp_total", "Vehicle inspections that put the vehicle out of service."),
    *[
        spec
        for basic, topic in BASIC_TOPICS.items()
        for spec in (
            _safety(f"{basic}_insp_w_viol", f"Inspections with a violation: {topic}."),
            _safety(
                f"{basic}_measure",
                f"FMCSA's severity- and time-weighted measure for {topic.split(':')[0]}. "
                "Higher is worse.",
            ),
            _safety(
                f"{basic}_ac",
                f"1 if an investigation in the previous 12 months found a serious breach on "
                f"{topic.split(':')[0]}.",
            ),
        )
    ],
)


@dataclass
class Dataset:
    """Features, label and dates for one snapshot."""

    X: pd.DataFrame
    y: pd.Series
    month: str
    as_of: dt.date
    label_start: dt.date
    label_end: dt.date
    # Columns of the plain feature set. ``None`` means every column of ``X``.
    base: list[str] | None = None

    @property
    def base_columns(self) -> list[str]:
        return list(self.X.columns) if self.base is None else self.base

    @property
    def fleet(self) -> pd.Series:
        return self.X["power_units"]


def _number(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series, errors="coerce")


def _date(series: pd.Series) -> pd.Series:
    return pd.to_datetime(series, format="%d-%b-%y", errors="coerce")


def assemble(
    census: pd.DataFrame,
    scores: pd.DataFrame,
    prior: pd.DataFrame,
    future: pd.DataFrame,
    as_of: dt.date,
    digit: int | None,
) -> tuple[pd.DataFrame, pd.Series]:
    """Join the sources. Carriers need at least one inspection and a census record."""
    scores = scores.copy()
    scores["dot"] = _number(scores.pop("DOT_NUMBER"))
    scores = scores.dropna(subset=["dot"]).astype({"dot": "int64"}).set_index("dot")
    for column in scores.columns:
        if column.endswith("_AC"):
            scores[column] = (scores[column].str.strip() == "Y").astype(float)
        else:
            scores[column] = _number(scores[column])
    scores = scores[scores["INSP_TOTAL"] > 0]
    if digit is not None:
        scores = scores[scores.index % 10 == digit]
    scores.columns = [c.lower() for c in scores.columns]

    census = census.copy()
    census["dot"] = _number(census["DOT_NUMBER"])
    census = census.dropna(subset=["dot"]).astype({"dot": "int64"}).set_index("dot")
    census = census[~census.index.duplicated()]
    census = census.loc[census.index.intersection(scores.index)]

    now = pd.Timestamp(as_of)
    added = _date(census["ADD_DATE"])
    # Two-digit years: a registration date after the snapshot really belongs to the 1900s.
    added = added.where(added <= now, added - pd.DateOffset(years=100))

    features = pd.DataFrame(
        {
            "power_units": _number(census["NBR_POWER_UNIT"]),
            "drivers": _number(census["DRIVER_TOTAL"]),
            "mileage": _number(census["MCS150_MILEAGE"]),
            "years_registered": (now - added).dt.days / 365.25,
            "days_since_update": (now - _date(census["MCS150_DATE"])).dt.days,
            "interstate": (census["CARRIER_OPERATION"].str.strip() == "A").astype(float),
            "hazmat": (census["HM_FLAG"].str.strip() == "Y").astype(float),
            "passenger": (census["PC_FLAG"].str.strip() == "Y").astype(float),
        },
        index=census.index,
    )
    features["prior_crashes"] = (
        prior.set_index("dot_number")["crashes"].reindex(features.index).fillna(0)
    )
    X = features.join(scores, how="inner").sort_index()
    X["power_units"] = X["power_units"].fillna(0)
    y = X.index.to_series().isin(future.loc[future["crashes"] > 0, "dot_number"]).astype(int)
    return X, y.rename("crash_next_12m")


def load_sources(month: str, raw_dir: Path, digit: int | None = 7) -> included.Sources:
    """Read one snapshot and its crashes from the federal files, downloading anything missing."""
    census_zip, scores_zip = data.download_snapshot(month, raw_dir)
    as_of = data.snapshot_date(census_zip, month)
    start, end = data.label_window(as_of)
    if end >= dt.date.today() - dt.timedelta(days=60):
        raise ValueError(
            f"Label window for {month} ends {end}; crash records for it are still arriving."
        )
    prior = data.fetch_crash_counts(
        as_of - dt.timedelta(days=365), as_of, raw_dir, digit, known_by=as_of
    )
    future = data.fetch_crash_counts(start, end, raw_dir, digit)
    records = data.fetch_crash_records(as_of, raw_dir, digit, engineering.HISTORY_YEARS)
    return included.Sources(
        as_of=as_of,
        census=data.load_census(census_zip),
        safety=data.load_scores(scores_zip),
        prior=prior,
        future=future,
        records=records,
    )


def build_dataset(
    month: str,
    raw_dir: Path,
    digit: int | None = 7,
    folder: Path | None = included.BENCHMARK_DIR,
) -> Dataset:
    """Build one snapshot and its labels.

    Uses the data included in ``folder`` when it covers the request. Otherwise, or with
    ``folder=None``, reads the federal files in ``raw_dir``, downloading anything missing.
    """
    sources = included.load(folder, month, digit) if folder else None
    if sources is None:
        sources = load_sources(month, raw_dir, digit)
    X, y = assemble(
        sources.census, sources.safety, sources.prior, sources.future, sources.as_of, digit
    )
    base = list(X.columns)
    X = X.join(engineering.rate_features(X)).join(
        engineering.history_features(sources.records, sources.as_of, X["power_units"])
    )
    start, end = data.label_window(sources.as_of)
    return Dataset(
        X=X, y=y, month=month, as_of=sources.as_of, label_start=start, label_end=end, base=base
    )
