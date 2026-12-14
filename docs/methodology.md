# Methodology

This page gives the design of the comparison and its limits. For an easier introduction, start with
the [tutorial](tutorial.md).

## Task

| | |
|---|---|
| Unit | One carrier with one or more inspections in the 24 months before the snapshot |
| Label | A federally recordable crash in the 12 months that start in the month after the snapshot |
| Snapshot | 25 September 2020 |
| Sample | USDOT numbers that end in 7: 34,212 carriers, 13.8% positive |

## Controls against data leaks

- Census and safety features come from files of the snapshot date. The code never uses the register of
  today for an earlier date.
- Crash history counts only the records that were in the federal system on the snapshot date.
- Some values are fitted: peer rates, credibility constants and percentiles. They learn from training
  rows only and never read the label.
- The USDOT number is not a feature.

## Models

[`models.py`](../hammerlane/models.py) contains the settings. We did not tune them.

| Model | Settings |
|---|---|
| `size_only` | Logistic regression on fleet size only: the minimum to beat |
| `logistic` | Median for empty values, log(1 + x), standard scale, logistic regression |
| `lightgbm` | 300 trees, learning rate 0.02, 15 leaves, 40 rows for each leaf, 80% row and column samples |
| `xgboost` | 300 trees, learning rate 0.02, depth 4, 80% row and column samples |
| `limix` | LimiX-2, 1 of its 32 ensemble pipelines, temperature 0.9, median for empty values |

LimiX-2 is a **tabular foundation model**. It does not train on this data. It reads a set of rows
with labels (the *context*) and predicts new rows in one operation.

## Splits and budgets

- Each run keeps 5,000 carriers for the test, with the same label ratio. We use the mean of three
  random splits.
- `same_context`: each model learns from the same 5,000 rows that LimiX gets as context.
- `all_rows`: the classic models learn from all 29,212 other carriers. In the next-year test, they
  learn from all 34,212. This is their usual use, and it keeps the comparison honest.

With one snapshot, the split is random. `--test-snapshot` trains on one snapshot and tests on a later
one. There must be 13 months or more between the two. Then the training labels are complete before the
test date.

The published time test trains on September 2020 and tests on October 2021
([results](../benchmarks/results/time_split/summary.md)). The two tests use different test carriers.
Thus the bootstrap samples each test separately
([changes](../benchmarks/results/time_split/change.md)). To make that table again, run
`python scripts/compare_time_split.py`.

## Metrics

| Metric | Meaning | Better |
|---|---|---|
| `roc_auc` | Probability that a carrier that crashed gets a higher position than one that did not | higher |
| `within_band_auc` | The same, but only among carriers in one fleet size group (0-1, 2-5, 6-20, 21-100, over 100), with the number of pairs as the weight | higher |
| `pr_auc` | Mean precision for all recall values; a random order gets 0.138 | higher |
| `ks` | Largest difference between the fractions of carriers with and without a crash above a score | higher |
| `lift_top_decile` | Crash rate of the 10% with the highest risk, divided by the mean rate | higher |
| `brier`, `log_loss` | Error of the predicted probabilities | lower |

## Uncertainty

We compare two models on the same test carriers. We use a bootstrap with 500 samples for each split
and report the mean of the splits with a 95% interval.

If an interval includes zero, the test cannot show a difference. The intervals show the effect of the
test carriers. They do not show the effect of the training rows.

## Feature blocks

We selected three blocks from published work before we tested them:

- `rates`: ratios to the exposure.
- `history`: a longer crash history with weights.
- `peers`: comparisons with similar fleets, with a credibility adjustment.

`python -m hammerlane ablation` measures each block with the classic models on all 34,212 carriers,
with 5 folds. [ablation.md](../benchmarks/results/ablation.md) has the results.

## Limitations

- **Crashes, not losses.** The data has no claims and no premiums.
- **One year forward only.** The first label year includes the pandemic. One later year does not show
  that the results stay stable for more years.
- **Exposure.** The number of inspections shows how much a carrier drives. Thus some of the advantage
  over fleet size can come from exposure and not from safety behavior.
- **Coverage.** The models give no score to carriers without an inspection.
- **Fault.** The data counts a crash if the carrier did not cause it.
- **No calibration.** The scores are not calibrated to the data of an insurer. Do not use them to make
  decisions about real companies.
