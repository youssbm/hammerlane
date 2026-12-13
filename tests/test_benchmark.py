import datetime as dt

import numpy as np
import pytest

from hammerlane import benchmark
from hammerlane.metrics import evaluate, within_band_auc


def test_size_only_ranking_scores_half_within_equal_fleets():
    fleet = np.array([1, 1, 3, 3, 300, 300])
    y = np.array([0, 1, 0, 1, 1, 0])
    assert within_band_auc(y, fleet.astype(float), fleet) == pytest.approx(0.5)


def test_perfect_scores():
    y = np.array([0, 0, 1, 1])
    metrics = evaluate(y, np.array([0.1, 0.2, 0.8, 0.9]), np.array([1, 1, 1, 1]))
    assert metrics["roc_auc"] == metrics["within_band_auc"] == metrics["ks"] == 1.0


def test_run_compares_budgets_on_the_same_test_rows(toy_dataset, tmp_path):
    train = toy_dataset("2020-09", dt.date(2020, 9, 25), 0)
    results = benchmark.run(
        train, ["size_only", "logistic"], context_rows=100, test_rows=200, repeats=2
    )
    assert set(results["budget"]) == {"same_context", "all_rows"}
    assert set(results["test_rows"]) == {200}
    assert set(results.loc[results.budget == "same_context", "train_rows"]) == {100}
    benchmark.save(results, tmp_path, "# Results")
    assert "within_band_auc" in (tmp_path / "summary.md").read_text(encoding="utf-8")


def test_out_of_time_split_rejects_overlapping_labels(toy_dataset):
    train = toy_dataset("2020-09", dt.date(2020, 9, 25), 0)
    close = toy_dataset("2021-03", dt.date(2021, 3, 25), 1)
    with pytest.raises(ValueError, match="13 months"):
        benchmark.split(train, close, 100, 0)
    later = toy_dataset("2021-10", dt.date(2021, 10, 25), 1)
    _, _, X_test, _ = benchmark.split(train, later, 100, 0)
    assert len(X_test) == 100
