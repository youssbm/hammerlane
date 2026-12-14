# Methodology

How the comparison is set up, and what it can and cannot show. For a gentler introduction, start with
the [tutorial](tutorial.md).

## Task

| | |
|---|---|
| Unit | One carrier with at least one inspection in the 24 months before the snapshot |
| Label | Any federally recordable crash in the 12 months starting the month after the snapshot |
| Snapshot | 25 September 2020 |
| Sample | USDOT numbers ending in 7: 34,212 carriers, 13.8% positive |

## Leakage controls

- Census and safety features come from files produced on the snapshot date. Today's register is never
  used to describe a past date.
- Crash history counts only records already entered in the federal system on the snapshot date.
- Anything fitted (peer rates, credibility constants, percentiles) learns from training rows only and
  never sees the label.
- The USDOT number is not a feature.

## Models

Settings are fixed in [`models.py`](../hammerlane/models.py). None is tuned on the test rows, or at
all.

| Model | Settings |
|---|---|
| `size_only` | Logistic regression on fleet size alone: the floor to beat |
| `logistic` | Median imputation, log(1 + x), standardisation, logistic regression |
| `lightgbm` | 300 trees, learning rate 0.02, 15 leaves, 40 rows per leaf, 80% row and column sampling |
| `xgboost` | 300 trees, learning rate 0.02, depth 4, 80% row and column sampling |
| `limix` | LimiX-2, 1 of its 32 ensemble pipelines, temperature 0.9, missing values median-filled |

LimiX-2 is a **tabular foundation model**. It is not trained on this data. It reads a set of labelled
example rows (the *context*) and predicts new rows in one pass.

## Splits and budgets

- Each run holds out 5,000 carriers, stratified on the label. Three random splits are averaged.
- `same_context`: every model learns from the same 5,000 rows that LimiX gets as context.
- `all_rows`: the classic models learn from all 29,212 other carriers (all 34,212 in the next-year
  test). This is how they would be used, and it keeps the comparison honest.

With one snapshot the split is random. `--test-snapshot` trains on one snapshot and tests on a later
one; the two must be at least 13 months apart so that training labels are complete before the test
date.

The published time test trains on September 2020 and tests on October 2021
([results](../benchmarks/results/time_split/summary.md)). The change from the same-year score uses
different test carriers on each side, so each side is bootstrapped on its own
([changes](../benchmarks/results/time_split/change.md)). Rebuild that table with
`python scripts/compare_time_split.py`.

## Metrics

| Metric | Meaning | Better |
|---|---|---|
| `roc_auc` | Chance a carrier that crashed is ranked above one that did not | higher |
| `within_band_auc` | The same, comparing only carriers in one fleet-size band (0-1, 2-5, 6-20, 21-100, over 100), weighted by the number of pairs | higher |
| `pr_auc` | Precision averaged over recall; 0.138 is what random scores | higher |
| `ks` | Largest gap between the share of crashers and non-crashers above a score | higher |
| `lift_top_decile` | Crash rate in the riskiest 10%, divided by the average rate | higher |
| `brier`, `log_loss` | Error of the predicted probabilities | lower |

## Uncertainty

Differences between two models are bootstrapped on the same test carriers (500 draws per split,
averaged over splits) and reported with a 95% interval. An interval that includes zero means the test
cannot tell the two apart. The intervals reflect which carriers were tested, not which rows each model
learned from.

## Feature blocks

Three blocks were chosen from published work before any was tested: exposure ratios (`rates`), a
longer weighted crash history (`history`) and peer comparisons with credibility shrinkage (`peers`).
`python -m hammerlane ablation` measures each one with the classic models on all 34,212 carriers,
using 5-fold out-of-fold predictions. Results are in
[ablation.md](../benchmarks/results/ablation.md).

## Limitations

- **Crashes, not losses.** No claims or premium data.
- **One year.** The label year overlaps the pandemic, and nothing is shown about stability over time.
- **Exposure.** Inspection counts partly measure how much a carrier drives, so some lift over fleet
  size may be exposure and not safety behaviour.
- **Coverage.** Carriers with no inspection are not scored.
- **Fault.** Crashes are counted regardless of who caused them.
- **Not calibrated to any insurer's book.** Do not use these scores for decisions about real
  companies.
