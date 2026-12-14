# Results

| File | Contents | Made by |
|---|---|---|
| [summary.md](results/summary.md), `summary.csv` | Means of three splits, for each feature set, model and budget | `benchmark` |
| [comparisons.md](results/comparisons.md) | Paired differences with 95% intervals | `benchmark` |
| `results.csv` | One row for each split, feature set, model and budget | `benchmark` |
| `config.json` | The settings of the run, which `--resume` checks | `benchmark` |
| [ablation.md](results/ablation.md), `ablation.csv` | The effect of each feature block, classic models, all carriers | `ablation` |
| [time_split/](results/time_split/summary.md) | The same files for training on September 2020 and test on October 2021 | `benchmark --test-snapshot 2021-10` |
| [time_split/change.md](results/time_split/change.md) | Change from the same-year scores to the next-year scores | `scripts/compare_time_split.py` |

`benchmark` also writes predictions to `results/predictions/`. For each test row, a file has the
predicted probability, the result and the fleet size. It has no carrier id. With these files, you can
calculate the paired intervals again without a new LimiX run.

## Columns

| Column | Meaning |
|---|---|
| `features` | Feature set: `base`, `rates`, `history`, `peers` or `all` |
| `model` | `size_only`, `logistic`, `lightgbm`, `xgboost` or `limix` |
| `budget` | `same_context` (5,000 training rows) or `all_rows` (29,212) |
| `n_features`, `train_rows`, `test_rows` | Size of the run |
| `base_rate` | Fraction of test carriers that crashed |
| `roc_auc` ... `log_loss` | Metrics, as the [methodology](../docs/methodology.md#metrics) defines them |
| `seconds` | Time to fit and predict, on a CPU |

## Published run

- September 2020 snapshot, random split, 5,000 test carriers, 3 splits.
- LimiX-2: weights `LimiX-2-1016.ckpt`, code commit `a917fa0`, config
  `cls_default_noretrieval_v2.json`, 1 of 32 ensemble pipelines, CPU only.
- The times are different on each computer. They are not a speed benchmark.

**Caution:** `python -m hammerlane benchmark` without `--out` overwrites the files in this folder.
