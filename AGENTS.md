# AGENTS.md - Hammerlane

These notes are for persons and AI agents that work in this repository.

## Project

This is a benchmark of tabular foundation models (LimiX-2 first) against classic machine learning. It
asks a question of commercial trucking insurance: will this carrier have a recordable crash in the
next 12 months? The data is public FMCSA data. It has no insurance claims or premiums. Thus the models
predict crashes, not losses.

## Rules that keep results honest

- **Point in time.** Features come from a snapshot with a date. History counts use only the crash
  records that were on file on the snapshot date. The label window starts in the next month.
- **Never use the census of today for an earlier snapshot.**
- **Use the same test rows for all models.** Report the two budgets: `same_context` and `all_rows`.
- **Fleet size is a problem.** Fleet size alone gets a high AUC. Report `within_band_auc` and the
  `size_only` baseline for each new model.
- **Out-of-time splits** must use snapshots that are 13 months or more apart. If you use a random split
  of one snapshot, say this.
- **Do not tune on test rows.** `models.py` contains the settings.

## Features

- Declare each feature one time, with its meaning. Use `features.BASE_SPECS` for source fields and
  `engineering.SPECS` for engineered features. Then run `python scripts/make_feature_docs.py`.
- A fitted value (peer rate, credibility constant, percentile) learns from training rows only and
  never from the label.
- Make the decision about a feature block before you test it. Measure it with
  `python -m hammerlane ablation`. Do not add or remove one feature at a time to increase a test score.

## Language and names

- Write all text in ASD-STE100 Simplified Technical English (STE). This includes documents, comments,
  messages and images.
- Use a maximum of 20 words in an instruction and 25 words in other sentences.
- Use the active voice and American spelling. Do not use "should", "may" or contractions.
- Give each feature a name that tells the reader what the value is. Use full words.

## Data and privacy

- `data/raw/` contains only the source files of the two published snapshots (2020-09 and 2021-10). Do
  not commit other files.
- The census files contain personal contact details. Never copy them or carrier names into code,
  fixtures, examples, issues or documents.
- To make `data/benchmark/` again, use `scripts/make_benchmark_data.py`. Never add contact fields or
  real USDOT numbers to it.
- Load only the columns that you name. Never add names, addresses, telephone numbers, email addresses
  or VINs as features, test fixtures or examples. Test fixtures are synthetic.

## LimiX

- Weights: `LimiX-2-1016.ckpt`. Code commit: `a917fa0`. Config: `cls_default_noretrieval_v2.json`.
- The weights are for non-commercial use. Never include them. The project must operate without them.
- When you publish results, give the model name "LimiX".

## Commands

```bash
python -m pytest -q
python -m ruff check hammerlane tests scripts examples
python -m hammerlane benchmark
```
