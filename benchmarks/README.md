# Results

| File | Contents | Made by |
|---|---|---|
| [summary.md](results/summary.md), `summary.csv` | Means over three splits, per feature set, model and budget | `benchmark` |
| [comparisons.md](results/comparisons.md) | Paired differences with 95% intervals | `benchmark` |
| `results.csv` | One row per split, feature set, model and budget | `benchmark` |
| `config.json` | The settings of the run, checked by `--resume` | `benchmark` |
| [ablation.md](results/ablation.md), `ablation.csv` | What each feature block adds, classic models, all carriers | `ablation` |
| [time_split/](results/time_split/summary.md) | The same files for training on September 2020 and testing on October 2021 | `benchmark --test-snapshot 2021-10` |
| [time_split/change.md](results/time_split/change.md) | Change from the same-year to the next-year scores | `scripts/compare_time_split.py` |

`benchmark` also writes predictions to `results/predictions/`: for each test row, the predicted
probability, the outcome and the fleet size, with no carrier id. They are included so the paired
intervals can be recomputed without rerunning LimiX.

## Columns

| Column | Meaning |
|---|---|
| `features` | Feature set: `base`, `rates`, `history`, `peers` or `all` |
| `model` | `size_only`, `logistic`, `lightgbm`, `xgboost` or `limix` |
| `budget` | `same_context` (5,000 training rows) or `all_rows` (29,212) |
| `n_features`, `train_rows`, `test_rows` | Size of the run |
| `base_rate` | Share of test carriers that crashed |
| `roc_auc` ... `log_loss` | Metrics, defined in the [methodology](../docs/methodology.md#metrics) |
| `seconds` | Time to fit and predict, on a CPU |

## Published run

- September 2020 snapshot, random split, 5,000 test carriers, 3 splits.
- LimiX-2: weights `LimiX-2-1016.ckpt`, code commit `a917fa0`, config
  `cls_default_noretrieval_v2.json`, 1 of 32 ensemble pipelines, CPU only.
- Times depend on the machine and are not a speed benchmark.

Running `python -m hammerlane benchmark` without `--out` overwrites the files here.
