"""The data shipped with the repository: no personal fields, and it builds the published table."""

from pathlib import Path

import pandas as pd

from hammerlane import data, included
from hammerlane.features import build_dataset

FOLDER = Path(__file__).resolve().parents[1] / "data" / "benchmark"


def test_only_the_columns_the_project_reads_are_shipped():
    sources = included.load(FOLDER, "2020-09", 7)
    assert list(sources.census.columns) == data.CENSUS_COLUMNS
    assert list(sources.records.columns) == [
        "dot_number",
        "report_number",
        "date",
        "fatalities",
        "injuries",
        "hazmat",
    ]


def test_carrier_numbers_are_made_up():
    sources = included.load(FOLDER, "2020-09", 7)
    for ids in (sources.census["DOT_NUMBER"], sources.safety["DOT_NUMBER"]):
        ids = ids.astype("int64")
        assert (ids > included.ID_BASE).all()
        assert (ids % 10 == 7).all()


def test_included_data_builds_the_table_without_downloading(tmp_path):
    table = build_dataset("2020-09", tmp_path, folder=FOLDER)
    assert len(table.y) == 34212
    assert round(float(table.y.mean()), 4) == 0.1378
    assert not list(tmp_path.iterdir())
    saved = pd.read_csv(FOLDER / "modelling_table.csv.gz", index_col="carrier_id")
    pd.testing.assert_frame_equal(
        saved[table.X.columns], table.X, check_dtype=False, check_names=False, rtol=1e-9
    )
    assert (saved["crash_next_12m"] == table.y).all()


def test_other_requests_are_not_served_from_the_folder():
    assert included.load(FOLDER, "2021-10", 7) is None
    assert included.load(FOLDER, "2020-09", None) is None
