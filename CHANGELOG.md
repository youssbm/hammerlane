# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
semantic versioning.

## [0.3.0] - 2026-12-14

### Added

- A next-year test: train on September 2020, test on October 2021, with all models. No score changed
  by more than chance could explain.
- The October 2021 source files in `data/raw/`, with pinned checksums. The census file includes
  carriers' contact details.
- `scripts/compare_time_split.py`, for the change between the two tests with intervals.

## [0.2.0] - 2026-12-14

### Added

- The benchmark data in `data/benchmark/`: the modelling table and the source rows behind it, without
  contact details or real USDOT numbers. The benchmark now runs with no download.
- The original federal files for the September 2020 snapshot in `data/raw/`, unchanged. The census
  file includes carriers' contact details as FMCSA publishes them.
- The saved test-set predictions.
- `--from-source`, to build from the federal files instead.

## [0.1.0] - 2026-12-14

First public release.

### Added

- Point-in-time table of 34,212 carriers from the September 2020 FMCSA census, safety and crash data,
  with a label for crashes in the following 12 months.
- 68 features, each described in a generated dictionary.
- Benchmark of LimiX-2, LightGBM, XGBoost, logistic regression and a fleet-size baseline, with a
  size-adjusted AUC, paired bootstrap intervals and a feature block ablation.
- Saved results for a random split of the 2020 snapshot.
- Tutorial, dataset guide, methodology, LimiX-2 setup guide and two example scripts.
