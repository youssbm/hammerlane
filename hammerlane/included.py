"""The benchmark data shipped in ``data/benchmark``, so nothing has to be downloaded.

It holds only the rows and columns the project reads. There are no names, addresses, telephone
numbers or email addresses, and USDOT and crash report numbers are replaced by made-up ids that keep
the original order, so results match a build from the source files.
"""

from __future__ import annotations

import datetime as dt
import json
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

BENCHMARK_DIR = Path("data/benchmark")
# Far above any real USDOT number, and ending in the sample digit.
ID_BASE = 900_000_000


@dataclass
class Sources:
    """Everything the modelling table is built from."""

    as_of: dt.date
    census: pd.DataFrame
    safety: pd.DataFrame
    prior: pd.DataFrame
    future: pd.DataFrame
    records: pd.DataFrame


def load(folder: Path, month: str, digit: int | None) -> Sources | None:
    """Return the included data if it covers this snapshot and sample, otherwise ``None``."""
    meta_path = folder / "meta.json"
    if not meta_path.exists():
        return None
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    if (meta["month"], meta["digit"]) != (month, digit):
        return None
    return Sources(
        as_of=dt.date.fromisoformat(meta["as_of"]),
        census=pd.read_csv(folder / "census.csv.gz", dtype=str),
        safety=pd.read_csv(folder / "safety.csv.gz", dtype=str),
        prior=pd.read_csv(folder / "crashes_year_before.csv.gz"),
        future=pd.read_csv(folder / "crashes_label_year.csv.gz"),
        records=pd.read_csv(folder / "crash_records.csv.gz", parse_dates=["date"]),
    )


def _csv(frame: pd.DataFrame, path: Path) -> None:
    # A fixed timestamp keeps the bytes the same from one build to the next.
    frame.to_csv(path, index=False, compression={"method": "gzip", "mtime": 0}, lineterminator="\n")


def export(sources: Sources, carriers: pd.Index, folder: Path, meta: dict) -> None:
    """Write the rows of the modelled ``carriers`` (sorted USDOT numbers) under made-up ids."""
    ids = pd.Series(
        [ID_BASE + rank * 10 + meta["digit"] for rank in range(1, len(carriers) + 1)],
        index=carriers,
    )

    def relabel(frame: pd.DataFrame, column: str) -> pd.DataFrame:
        dot = pd.to_numeric(frame[column], errors="coerce")
        out = frame[dot.isin(carriers)].copy()
        out[column] = dot[dot.isin(carriers)].astype("int64").map(ids)
        return out

    census = relabel(sources.census, "DOT_NUMBER").drop_duplicates("DOT_NUMBER")
    records = relabel(sources.records, "dot_number").sort_values(["dot_number", "date"])
    records["report_number"] = range(1, len(records) + 1)

    folder.mkdir(parents=True, exist_ok=True)
    _csv(census.sort_values("DOT_NUMBER"), folder / "census.csv.gz")
    _csv(relabel(sources.safety, "DOT_NUMBER").sort_values("DOT_NUMBER"), folder / "safety.csv.gz")
    for name, frame in (("year_before", sources.prior), ("label_year", sources.future)):
        _csv(
            relabel(frame, "dot_number").sort_values("dot_number"),
            folder / f"crashes_{name}.csv.gz",
        )
    _csv(records, folder / "crash_records.csv.gz")
    (folder / "meta.json").write_text(
        json.dumps({**meta, "as_of": sources.as_of.isoformat()}, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
