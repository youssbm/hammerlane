import datetime as dt

import pytest
from conftest import write_zip

from hammerlane import data


def test_label_window_starts_after_the_snapshot():
    start, end = data.label_window(dt.date(2020, 9, 25))
    assert (start, end) == (dt.date(2020, 10, 1), dt.date(2021, 9, 30))
    assert data.label_window(dt.date(2020, 12, 31))[0] == dt.date(2021, 1, 1)


def test_file_names():
    assert data.file_names("2020-09") == (
        "FMCSA_CENSUS1_2020Sep.zip",
        "SMS_AB_PassProperty_2020Sep.zip",
    )


def test_snapshot_date_comes_from_the_readme(tmp_path, census):
    path = tmp_path / "census.zip"
    write_zip(path, "census.txt", census, readme="from a data run of 09/25/2020.")
    assert data.snapshot_date(path, "2020-09") == dt.date(2020, 9, 25)
    write_zip(path, "census.txt", census)
    assert data.snapshot_date(path, "2020-09") == dt.date(2020, 9, 30)


def test_census_loader_never_reads_contact_details(tmp_path, census):
    census["TELEPHONE"] = "555-0100"
    census["EMAIL_ADDRESS"] = "someone@example.test"
    path = tmp_path / "census.zip"
    write_zip(path, "census.txt", census)
    loaded = data.load_census(path)
    assert set(loaded.columns) == set(data.CENSUS_COLUMNS)


def test_checksum_mismatch_is_rejected(tmp_path):
    for name in data.file_names("2020-09"):
        (tmp_path / name).write_bytes(b"not the real file")
    with pytest.raises(ValueError, match="Checksum mismatch"):
        data.download_snapshot("2020-09", tmp_path)


def test_crash_query_is_point_in_time_and_cached(tmp_path, monkeypatch):
    seen = []

    def fake_query(params):
        seen.append(params["$where"])
        return [{"dot_number": "7", "crashes": "2"}, {"dot_number": "007", "crashes": "1"}]

    monkeypatch.setattr(data, "_query", fake_query)
    args = (dt.date(2019, 9, 26), dt.date(2020, 9, 25), tmp_path, 7)
    frame = data.fetch_crash_counts(*args, known_by=dt.date(2020, 9, 25))
    assert frame.to_dict("records") == [{"dot_number": 7, "crashes": 3}]
    assert "add_date <= '20200925 2359'" in seen[0]
    assert "dot_number like '%7'" in seen[0]
    data.fetch_crash_counts(*args, known_by=dt.date(2020, 9, 25))
    assert len(seen) == 1
