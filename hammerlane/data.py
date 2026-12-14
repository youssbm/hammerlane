"""Download and load the public FMCSA sources.

Two archived monthly files (census and safety) give the data of each carrier on a snapshot date.
The crash counts come from the public FMCSA Crash File API. The code reads no contact details: the
loaders read named columns only.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

ARCHIVE = "https://web.archive.org/web/{timestamp}id_/https://ai.fmcsa.dot.gov/SMS/files/{name}"
CRASH_API = "https://data.transportation.gov/resource/aayw-vxb3.json"
CENSUS_NAME = "FMCSA_CENSUS1_{tag}.zip"
SCORES_NAME = "SMS_AB_PassProperty_{tag}.zip"

# Snapshot month -> Wayback Machine capture times of the (census, safety) files. Only 2020-09 and
# 2021-10 are downloaded and checked. The archive index shows the others, but they are not checked.
SNAPSHOTS: dict[str, tuple[str, str]] = {
    "2016-09": ("20161103113850", "20161103120011"),
    "2016-10": ("20170126020754", "20170309204825"),
    "2020-09": ("20201017113500", "20201017121244"),
    "2021-02": ("20210321022311", "20210321022730"),
    "2021-03": ("20210624190713", "20210624234954"),
    "2021-08": ("20210909115912", "20211014215219"),
    "2021-10": ("20211121065343", "20211121072252"),
    "2022-04": ("20220527184423", "20220527184555"),
    "2023-03": ("20230510054625", "20230510075133"),
    "2023-04": ("20230606002604", "20230606000810"),
    "2023-12": ("20241223223707", "20250717155635"),
    "2024-03": ("20240506043055", "20240506043054"),
    "2024-04": ("20240714113811", "20240714114113"),
    "2024-08": ("20240927174312", "20240927113652"),
    "2024-10": ("20241128091119", "20241128180144"),
    "2024-11": ("20250113041332", "20241229061418"),
    "2024-12": ("20250110123845", "20250206020255"),
    "2025-01": ("20250321213934", "20250316035046"),
    "2025-02": ("20250324170336", "20250321222255"),
    "2025-04": ("20250606004728", "20250606005350"),
    "2025-07": ("20250826182026", "20250826182008"),
}

SHA256 = {
    "FMCSA_CENSUS1_2020Sep.zip": "ca6eaa02c8a4d52e1ab53ed99c53544d17efa649714acc6f775f8e7feb51502f",
    "SMS_AB_PassProperty_2020Sep.zip": "66fe9ee5d8013e51f2dd062c9982c646a1c07491b3909619aef3d2345103cba7",
    "FMCSA_CENSUS1_2021Oct.zip": "2e7b8560b607446223ccb84fe69e30269c615d3f5139b642927f44bb7552e0fd",
    "SMS_AB_PassProperty_2021Oct.zip": "8f6d991f918b3056af1735dc8a91377802101b42825a9c237250ef46b3badd0e",
}

CENSUS_COLUMNS = [
    "DOT_NUMBER",
    "CARRIER_OPERATION",
    "HM_FLAG",
    "PC_FLAG",
    "MCS150_DATE",
    "MCS150_MILEAGE",
    "ADD_DATE",
    "NBR_POWER_UNIT",
    "DRIVER_TOTAL",
]


def file_names(month: str) -> tuple[str, str]:
    """Give the census and safety file names for a ``YYYY-MM`` snapshot."""
    tag = dt.datetime.strptime(month, "%Y-%m").strftime("%Y%b")
    return CENSUS_NAME.format(tag=tag), SCORES_NAME.format(tag=tag)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def download_snapshot(month: str, raw_dir: Path) -> list[Path]:
    """Get the two archived files of a snapshot. Compare the known checksums."""
    if month not in SNAPSHOTS:
        raise ValueError(f"Unknown snapshot {month!r}. Select one of: {', '.join(SNAPSHOTS)}")
    raw_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, timestamp in zip(file_names(month), SNAPSHOTS[month]):
        target = raw_dir / name
        if not target.exists():
            partial = target.with_suffix(".part")
            urllib.request.urlretrieve(ARCHIVE.format(timestamp=timestamp, name=name), partial)
            partial.replace(target)
        actual = sha256(target)
        expected = SHA256.get(name)
        if expected and actual != expected:
            raise ValueError(f"Checksum mismatch for {name}. The file has {actual}")
        print(f"{name}: sha256 {actual}{' (verified)' if expected else ' (no stored checksum)'}")
        paths.append(target)
    return paths


def _read_member(path: Path, columns: list[str] | None) -> pd.DataFrame:
    with zipfile.ZipFile(path) as archive:
        members = [
            n
            for n in archive.namelist()
            if n.lower().endswith(".txt") and not n.lower().startswith("readme")
        ]
        if len(members) != 1:
            raise ValueError(f"{path.name} must contain one data file, but it contains {members}")
        with archive.open(members[0]) as handle:
            return pd.read_csv(
                handle, usecols=columns, encoding="latin-1", dtype=str, low_memory=False
            )


def snapshot_date(census_zip: Path, month: str) -> dt.date:
    """The date of the FMCSA data run, from the census ReadMe.

    If the ReadMe has no date, the result is the last day of the month.
    """
    with zipfile.ZipFile(census_zip) as archive:
        for name in archive.namelist():
            if name.lower().startswith("readme"):
                text = archive.read(name).decode("latin-1")
                match = re.search(r"data run of\s+(\d{2}/\d{2}/\d{4})", text)
                if match:
                    return dt.datetime.strptime(match.group(1), "%m/%d/%Y").date()
    first = dt.datetime.strptime(month, "%Y-%m").date()
    return (first + dt.timedelta(days=32)).replace(day=1) - dt.timedelta(days=1)


def load_census(path: Path) -> pd.DataFrame:
    return _read_member(path, CENSUS_COLUMNS)


def load_scores(path: Path) -> pd.DataFrame:
    return _read_member(path, None)


def label_window(as_of: dt.date) -> tuple[dt.date, dt.date]:
    """The 12 months that start on the first day of the month after the snapshot."""
    start = (as_of.replace(day=1) + dt.timedelta(days=32)).replace(day=1)
    end = start.replace(year=start.year + 1) - dt.timedelta(days=1)
    return start, end


def _query(params: dict[str, str]) -> list[dict[str, str]]:
    url = CRASH_API + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=300) as response:
        return json.load(response)


def fetch_crash_counts(
    start: dt.date,
    end: dt.date,
    raw_dir: Path,
    digit: int | None,
    known_by: dt.date | None = None,
) -> pd.DataFrame:
    """Count the recordable crashes of each carrier between two dates. Save the result as CSV.

    ``known_by`` keeps only the records that were in the federal system on that date. Thus history
    features do not use late reports. ``digit`` keeps the USDOT numbers that end in that digit (a
    10% sample). ``None`` keeps all carriers.
    """
    tag = "all" if digit is None else f"digit{digit}"
    suffix = f"_known{known_by:%Y%m%d}" if known_by else ""
    cache = raw_dir / f"crashes_{start:%Y%m%d}_{end:%Y%m%d}_{tag}{suffix}.csv"
    if cache.exists():
        return pd.read_csv(cache)

    where = [
        f"report_date between '{start:%Y%m%d}' and '{end:%Y%m%d}'",
        "federal_recordable='Y'",
        "dot_number is not null",
    ]
    if digit is not None:
        where.append(f"dot_number like '%{digit}'")
    if known_by:
        where.append(f"add_date <= '{known_by:%Y%m%d} 2359'")

    rows: list[dict[str, str]] = []
    page = 50_000
    while True:
        batch = _query(
            {
                "$select": "dot_number,count(distinct report_number) as crashes",
                "$where": " and ".join(where),
                "$group": "dot_number",
                "$order": "dot_number",
                "$limit": str(page),
                "$offset": str(len(rows)),
            }
        )
        rows.extend(batch)
        if len(batch) < page:
            break

    frame = pd.DataFrame(rows, columns=["dot_number", "crashes"])
    frame["dot_number"] = pd.to_numeric(frame["dot_number"], errors="coerce")
    frame["crashes"] = pd.to_numeric(frame["crashes"], errors="coerce")
    frame = frame.dropna().astype("int64")
    frame = frame.groupby("dot_number", as_index=False)["crashes"].sum()
    raw_dir.mkdir(parents=True, exist_ok=True)
    frame.to_csv(cache, index=False)
    return frame


def fetch_crash_records(
    as_of: dt.date, raw_dir: Path, digit: int | None, years: int = 5
) -> pd.DataFrame:
    """One row for each carrier and crash report on file on the snapshot date. Save it as CSV."""
    tag = "all" if digit is None else f"digit{digit}"
    cache = raw_dir / f"crash_records_{as_of:%Y%m%d}_{years}y_{tag}.csv"
    if cache.exists():
        return pd.read_csv(cache, parse_dates=["date"])

    start = as_of - dt.timedelta(days=365 * years + 1)
    where = [
        f"report_date between '{start:%Y%m%d}' and '{as_of:%Y%m%d}'",
        "federal_recordable='Y'",
        "dot_number is not null",
        f"add_date <= '{as_of:%Y%m%d} 2359'",
    ]
    if digit is not None:
        where.append(f"dot_number like '%{digit}'")
    columns = [
        "dot_number",
        "report_number",
        "report_date",
        "fatalities",
        "injuries",
        "hazmat_released",
    ]
    rows: list[dict[str, str]] = []
    page = 50_000
    while True:
        batch = _query(
            {
                "$select": ",".join(columns),
                "$where": " and ".join(where),
                "$order": ":id",
                "$limit": str(page),
                "$offset": str(len(rows)),
            }
        )
        rows.extend(batch)
        if len(batch) < page:
            break

    frame = pd.DataFrame(rows, columns=columns)
    frame["dot_number"] = pd.to_numeric(frame["dot_number"], errors="coerce")
    frame["date"] = pd.to_datetime(frame["report_date"], format="%Y%m%d", errors="coerce")
    for column in ("fatalities", "injuries"):
        frame[column] = pd.to_numeric(frame[column], errors="coerce").fillna(0).astype(int)
    frame["hazmat"] = (frame["hazmat_released"] == "Y").astype(int)
    frame = frame.dropna(subset=["dot_number", "date"]).astype({"dot_number": "int64"})
    # A crash with more than one vehicle of a carrier has one record for each vehicle.
    frame = frame.groupby(["dot_number", "report_number"], as_index=False)[
        ["date", "fatalities", "injuries", "hazmat"]
    ].max()
    raw_dir.mkdir(parents=True, exist_ok=True)
    frame.to_csv(cache, index=False)
    return frame
