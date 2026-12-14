"""Make the feature table: one row for each inspected carrier and snapshot."""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from hammerlane import data, engineering, included
from hammerlane.engineering import CATEGORY_EXAMPLES, CATEGORY_TOPICS, FeatureSpec

SIZE_FEATURES = ["vehicle_count"]
LABEL = "crash_in_next_12_months"

# The prefix of each safety category in the FMCSA safety file.
SOURCE_PREFIXES = {
    "unsafe_driving": "UNSAFE_DRIV",
    "driving_hours": "HOS_DRIV",
    "driver_fitness": "DRIV_FIT",
    "drugs_alcohol": "CONTR_SUBST",
    "vehicle_maintenance": "VEH_MAINT",
}
# Column of the safety file -> feature name.
SAFETY_COLUMNS = {
    "INSP_TOTAL": "inspection_count",
    "DRIVER_INSP_TOTAL": "driver_inspection_count",
    "DRIVER_OOS_INSP_TOTAL": "driver_out_of_service_inspection_count",
    "VEHICLE_INSP_TOTAL": "vehicle_inspection_count",
    "VEHICLE_OOS_INSP_TOTAL": "vehicle_out_of_service_inspection_count",
    **{
        f"{prefix}_{suffix}": name.format(category)
        for category, prefix in SOURCE_PREFIXES.items()
        for suffix, name in (
            ("INSP_W_VIOL", "{}_violation_inspection_count"),
            ("MEASURE", "{}_severity_score"),
            ("AC", "has_serious_{}_violation"),
        )
    },
}
_SOURCE_OF = {feature: column for column, feature in SAFETY_COLUMNS.items()}


def _census(name: str, formula: str, meaning: str) -> FeatureSpec:
    return FeatureSpec(name, "census", formula, meaning)


def _safety(name: str, meaning: str) -> FeatureSpec:
    return FeatureSpec(name, "safety", f"safety file `{_SOURCE_OF[name]}`", meaning)


# The base features. They come from the source files with few changes or no changes.
BASE_SPECS: tuple[FeatureSpec, ...] = (
    _census("vehicle_count", "census `NBR_POWER_UNIT`", "The trucks and buses in the fleet."),
    _census("driver_count", "census `DRIVER_TOTAL`", "The drivers that the carrier reports."),
    _census(
        "annual_miles",
        "census `MCS150_MILEAGE`",
        "Miles in one year, from the last registration form. It can be old or empty.",
    ),
    _census(
        "registration_age_years",
        "snapshot date - `ADD_DATE`",
        "Years in the federal register.",
    ),
    _census(
        "days_since_form_update",
        "snapshot date - `MCS150_DATE`",
        "Days since the carrier sent its last registration form.",
    ),
    _census("is_interstate", "1 if `CARRIER_OPERATION` is A", "Operates across state lines."),
    _census(
        "carries_hazardous_materials",
        "1 if `HM_FLAG` is Y",
        "Carries a quantity of hazardous material that makes a warning sign mandatory.",
    ),
    _census("carries_passengers", "1 if `PC_FLAG` is Y", "Carries passengers."),
    FeatureSpec(
        "crashes_last_12_months",
        "crash",
        "recordable crashes in the 365 days before the snapshot, as on file on that date",
        "The number of crashes in the last year.",
    ),
    _safety("inspection_count", "Roadside inspections in the last 24 months."),
    _safety("driver_inspection_count", "Inspections that examined the driver."),
    _safety(
        "driver_out_of_service_inspection_count",
        "Driver inspections that put the driver out of service.",
    ),
    _safety("vehicle_inspection_count", "Inspections that examined the vehicle."),
    _safety(
        "vehicle_out_of_service_inspection_count",
        "Vehicle inspections that put the vehicle out of service.",
    ),
    *[
        spec
        for category, topic in CATEGORY_TOPICS.items()
        for spec in (
            _safety(
                f"{category}_violation_inspection_count",
                f"Inspections with a violation of {topic} rules, such as "
                f"{CATEGORY_EXAMPLES[category]}.",
            ),
            _safety(
                f"{category}_severity_score",
                f"The FMCSA score for {topic}, with weights for severity and age. Higher is worse.",
            ),
            _safety(
                f"has_serious_{category}_violation",
                f"1 if an investigation in the last 12 months found a serious violation of "
                f"{topic} rules.",
            ),
        )
    ],
)


@dataclass
class Dataset:
    """The features, label and dates of one snapshot."""

    X: pd.DataFrame
    y: pd.Series
    month: str
    as_of: dt.date
    label_start: dt.date
    label_end: dt.date
    # Columns of the base feature set. ``None`` means all columns of ``X``.
    base: list[str] | None = None

    @property
    def base_columns(self) -> list[str]:
        return list(self.X.columns) if self.base is None else self.base

    @property
    def fleet(self) -> pd.Series:
        return self.X["vehicle_count"]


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
    """Join the sources. A carrier must have one or more inspections and a census record."""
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
    scores = scores.rename(columns=SAFETY_COLUMNS)

    census = census.copy()
    census["dot"] = _number(census["DOT_NUMBER"])
    census = census.dropna(subset=["dot"]).astype({"dot": "int64"}).set_index("dot")
    census = census[~census.index.duplicated()]
    census = census.loc[census.index.intersection(scores.index)]

    now = pd.Timestamp(as_of)
    added = _date(census["ADD_DATE"])
    # The years have two digits. A date after the snapshot is from the 1900s.
    added = added.where(added <= now, added - pd.DateOffset(years=100))

    features = pd.DataFrame(
        {
            "vehicle_count": _number(census["NBR_POWER_UNIT"]),
            "driver_count": _number(census["DRIVER_TOTAL"]),
            "annual_miles": _number(census["MCS150_MILEAGE"]),
            "registration_age_years": (now - added).dt.days / 365.25,
            "days_since_form_update": (now - _date(census["MCS150_DATE"])).dt.days,
            "is_interstate": (census["CARRIER_OPERATION"].str.strip() == "A").astype(float),
            "carries_hazardous_materials": (census["HM_FLAG"].str.strip() == "Y").astype(float),
            "carries_passengers": (census["PC_FLAG"].str.strip() == "Y").astype(float),
        },
        index=census.index,
    )
    features["crashes_last_12_months"] = (
        prior.set_index("dot_number")["crashes"].reindex(features.index).fillna(0)
    )
    X = features.join(scores, how="inner").sort_index()
    X["vehicle_count"] = X["vehicle_count"].fillna(0)
    y = X.index.to_series().isin(future.loc[future["crashes"] > 0, "dot_number"]).astype(int)
    return X, y.rename(LABEL)


def load_sources(month: str, raw_dir: Path, digit: int | None = 7) -> included.Sources:
    """Read one snapshot and its crashes from the federal files. Download the missing files."""
    census_zip, scores_zip = data.download_snapshot(month, raw_dir)
    as_of = data.snapshot_date(census_zip, month)
    start, end = data.label_window(as_of)
    if end >= dt.date.today() - dt.timedelta(days=60):
        raise ValueError(
            f"The label window for {month} ends on {end}. Its crash records are not complete."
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
    """Make the table and labels for one snapshot.

    Use the data in ``folder`` if it has the requested snapshot and sample. If it does not, or if
    ``folder`` is ``None``, read the federal files in ``raw_dir`` and download the missing files.
    """
    sources = included.load(folder, month, digit) if folder else None
    if sources is None:
        sources = load_sources(month, raw_dir, digit)
    X, y = assemble(
        sources.census, sources.safety, sources.prior, sources.future, sources.as_of, digit
    )
    base = list(X.columns)
    X = X.join(engineering.rate_features(X)).join(
        engineering.history_features(sources.records, sources.as_of, X["vehicle_count"])
    )
    start, end = data.label_window(sources.as_of)
    return Dataset(
        X=X, y=y, month=month, as_of=sources.as_of, label_start=start, label_end=end, base=base
    )
