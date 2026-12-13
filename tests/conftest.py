"""Tiny synthetic stand-ins for the FMCSA files. No real carrier data is used in tests."""

from __future__ import annotations

import datetime as dt
import zipfile

import numpy as np
import pandas as pd
import pytest

SCORE_COLUMNS = ["DOT_NUMBER", "INSP_TOTAL", "UNSAFE_DRIV_MEASURE", "UNSAFE_DRIV_AC"]


def write_zip(path, data_name, frame, readme=""):
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr(data_name, frame.to_csv(index=False))
        archive.writestr("ReadMe_Test.txt", readme)


@pytest.fixture
def census():
    return pd.DataFrame(
        {
            "DOT_NUMBER": ["7", "17", "27", "37", "8"],
            "CARRIER_OPERATION": ["A", "A", "B", "A", "A"],
            "HM_FLAG": ["N", "Y", "N", "N", "N"],
            "PC_FLAG": ["N", "N", "N", "Y", "N"],
            "MCS150_DATE": ["01-JAN-20", "15-JUN-20", None, "01-JAN-19", "01-JAN-20"],
            "MCS150_MILEAGE": ["1000", None, "5000", "10", "1"],
            "ADD_DATE": ["01-JUN-74", "23-JAN-02", "01-JAN-19", "01-JAN-19", "01-JAN-19"],
            "NBR_POWER_UNIT": ["1", "4", "30", "200", "2"],
            "DRIVER_TOTAL": ["1", "5", "33", "210", "2"],
        }
    )


@pytest.fixture
def scores():
    return pd.DataFrame(
        [
            ["7", "3", "0", "N"],
            ["17", "1", "2.5", "Y"],
            ["27", "0", "0", "N"],
            ["37", "9", "12", "N"],
            ["8", "2", "1", "N"],
        ],
        columns=SCORE_COLUMNS,
    )


@pytest.fixture
def as_of():
    return dt.date(2020, 9, 25)


@pytest.fixture
def toy_dataset():
    """A larger synthetic table where bigger fleets and higher measures crash more often."""
    from hammerlane.features import Dataset

    def make(month, as_of, seed):
        rng = np.random.default_rng(seed)
        size = rng.integers(1, 150, 600)
        measure = rng.random(600) * 10
        logit = -3 + 0.02 * size + 0.3 * measure
        y = pd.Series((rng.random(600) < 1 / (1 + np.exp(-logit))).astype(int))
        X = pd.DataFrame({"power_units": size.astype(float), "measure": measure})
        start = dt.date(as_of.year, as_of.month + 1, 1)
        end = start.replace(year=start.year + 1) - dt.timedelta(days=1)
        return Dataset(X, y, month, as_of, start, end)

    return make
