import datetime as dt

import numpy as np
import pandas as pd
import pytest

from hammerlane import engineering

AS_OF = dt.date(2020, 9, 25)


def table(n=40, seed=0):
    rng = np.random.default_rng(seed)
    X = pd.DataFrame(
        {
            "vehicle_count": rng.integers(1, 40, n).astype(float),
            "driver_count": rng.integers(1, 40, n).astype(float),
            "annual_miles": rng.integers(0, 2, n) * 50_000.0,
            "registration_age_years": rng.random(n) * 10,
            "days_since_form_update": rng.integers(0, 1500, n).astype(float),
            "inspection_count": rng.integers(1, 20, n).astype(float),
        }
    )
    for kind in ("driver", "vehicle"):
        X[f"{kind}_inspection_count"] = X["inspection_count"]
        X[f"{kind}_out_of_service_inspection_count"] = (
            X["inspection_count"] * rng.random(n)
        ).round()
    for category in engineering.SAFETY_CATEGORIES:
        X[f"{category}_violation_inspection_count"] = (
            X["inspection_count"] * rng.random(n)
        ).round()
        X[f"{category}_severity_score"] = rng.random(n)
        X[f"has_serious_{category}_violation"] = 0.0
    for name in engineering.names("history"):
        X[name] = rng.integers(0, 3, n).astype(float)
    return X


def records(*rows):
    columns = ["dot_number", "date", "fatalities", "injuries", "hazmat"]
    frame = pd.DataFrame(rows, columns=columns)
    frame["date"] = pd.to_datetime(frame["date"])
    return frame


def test_every_feature_is_declared_once():
    declared = [s.name for s in engineering.SPECS]
    assert len(declared) == len(set(declared))
    X = table()
    assert list(engineering.rate_features(X).columns) == engineering.names("rates")


def test_history_weights_recency_and_severity_and_ignores_the_future():
    vehicles = pd.Series([2.0, 1.0], index=[7, 17])
    out = engineering.history_features(
        records(
            (7, "2020-09-01", 0, 1, 0),  # recent injury: time weight 3 x severity 2
            (7, "2019-03-01", 0, 0, 1),  # 12 to 24 months, tow-away with hazmat: 1 x 2
            (7, "2017-01-01", 0, 0, 0),  # older than 24 months
            (7, "2020-10-05", 1, 0, 0),  # after the snapshot
        ),
        AS_OF,
        vehicles,
    )
    assert out.loc[7, "crashes_0_to_6_months_ago"] == 1
    assert out.loc[7, "crashes_12_to_24_months_ago"] == 1
    assert out.loc[7, "crashes_24_to_60_months_ago"] == 1
    assert out.loc[7, "fatal_crashes_last_24_months"] == 0
    assert out.loc[7, "weighted_crash_score"] == 8
    assert out.loc[7, "days_since_last_crash"] == 24
    assert out.loc[7, "crashes_per_vehicle_last_24_months"] == 1.0
    assert out.loc[17, "days_since_last_crash"] == 365 * engineering.HISTORY_YEARS


def test_credibility_pulls_small_fleets_toward_the_peer_rate():
    claims = np.array([0.0, 0.0, 8.0, 0.0, 6.0, 0.0])
    exposure = np.array([2.0, 2.0, 4.0, 4.0, 2.0, 40.0])
    mean, k = engineering.buhlmann_straub(claims, exposure)
    assert mean == pytest.approx(claims.sum() / exposure.sum())
    assert 0 < k < np.inf
    shrunk = (claims + k * mean) / (exposure + k)
    assert np.all(np.abs(shrunk - mean) <= np.abs(claims / exposure - mean) + 1e-12)


def test_no_real_spread_means_no_credibility():
    _, k = engineering.buhlmann_straub(np.array([1.0, 1.0, 1.0]), np.array([4.0, 4.0, 4.0]))
    assert k == np.inf


def test_peer_statistics_come_from_the_fit_rows_only():
    fit, test = table(60, 1), table(20, 2)
    base = [c for c in fit.columns if c not in engineering.names("history")]
    _, alone = engineering.apply("peers", fit, test.iloc[:1], base)
    _, together = engineering.apply("peers", fit, test, base)
    pd.testing.assert_frame_equal(alone, together.iloc[:1])


def test_feature_sets_add_columns_to_the_base():
    fit, test = table(60, 1), table(20, 2)
    fit, test = (f.join(engineering.rate_features(f)) for f in (fit, test))
    base = ["vehicle_count", "driver_count"]
    sizes = {
        name: engineering.apply(name, fit, test, base)[0].shape[1]
        for name in engineering.FEATURE_SETS
    }
    assert sizes["base"] == 2
    assert sizes["all"] == 2 + len(engineering.SPECS)
    assert sizes["rates"] == 2 + len(engineering.names("rates"))
