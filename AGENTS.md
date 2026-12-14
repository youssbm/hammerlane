# AGENTS.md - Hammerlane

Operating notes for people and AI agents working in this repository.

## What this is

A benchmark of tabular foundation models (LimiX-2 first) against classic machine learning on a
commercial trucking underwriting question: will this carrier have a recordable crash in the next
12 months? The data is public FMCSA data. There are no insurance claims or premiums in it, so this
predicts crashes, not losses.

## Rules that keep results honest

- **Point in time.** Features come from a dated snapshot. History counts use only crash records
  already entered on the snapshot date. The label window starts the following month.
- **Never use today's census for a past snapshot.**
- **Same test rows for every model.** Report both budgets: `same_context` and `all_rows`.
- **Size is the trap.** Fleet size alone reaches a high AUC. Always report `within_band_auc` and the
  `size_only` baseline next to any new model.
- **Out-of-time splits** need snapshots at least 13 months apart. A random split of one snapshot must
  be described as such.
- **No tuning on test rows.** Hyperparameters are fixed in `models.py`.

## Features

- Declare every feature once, with a plain-language meaning: source fields in `features.BASE_SPECS`,
  engineered ones in `engineering.SPECS`. Then run `python scripts/make_feature_docs.py`.
- Anything fitted (peer rates, credibility constants, percentiles) learns from training rows only and
  never from the label.
- Decide a feature block before testing it, and judge it with `python -m hammerlane ablation`. Do not
  add or drop features one at a time to improve a test score.

## Data and privacy

- `data/raw/` tracks only the source files of the two published snapshots (2020-09 and 2021-10).
  Do not commit others.
- The census files contain personal contact details. Never copy them or carrier names into code,
  fixtures, examples, issues or documents.
- Rebuild `data/benchmark/` with `scripts/make_benchmark_data.py`; never add contact fields or real
  USDOT numbers to it.
- Load named columns only. Never add names, addresses, phone numbers, email or VINs as features,
  test fixtures or examples. Test fixtures are synthetic.

## LimiX

- Weights: `LimiX-2-1016.ckpt`. Code commit: `a917fa0`. Config: `cls_default_noretrieval_v2.json`.
- The weights are non-commercial and are never bundled. The project must run without them.
- Disclose the model name "LimiX" when publishing results.

## Commands

```bash
python -m pytest -q
python -m ruff check hammerlane tests scripts examples
python -m hammerlane benchmark
```
