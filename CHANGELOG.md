# Changelog

The format is from [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). The project uses
semantic versioning.

## [0.4.0] - 2026-12-14

This release changes the names of the features and of one data file. Code that uses the old names
does not operate with this version.

### Changed

- **Breaking change:** all features and the label have new names. The new names tell the reader what
  each value is. [Feature name changes](docs/feature-names.md) lists the old and new names. The values
  and the results did not change.
- The file `data/benchmark/modelling_table.csv.gz` is now `feature_table.csv.gz`.
- All text is now in ASD-STE100 Simplified Technical English: documents, comments, messages and
  images.

### How to change your code

- Replace each old feature name with the new name from
  [Feature name changes](docs/feature-names.md).
- Replace the label `crash_next_12m` with `crash_in_next_12_months`.
- Read `data/benchmark/feature_table.csv.gz`, not `modelling_table.csv.gz`.

## [0.3.0] - 2026-12-14

### Added

- A next-year test: training on September 2020, test on October 2021, with all models. Chance can
  explain all score changes.
- The October 2021 source files in `data/raw/`, with stored checksums. The census file includes the
  contact details of carriers.
- `scripts/compare_time_split.py`, which gives the change between the two tests with intervals.

## [0.2.0] - 2026-12-14

### Added

- The benchmark data in `data/benchmark/`: the feature table and its source rows, without contact
  details or real USDOT numbers. No download is necessary to run the benchmark.
- The original federal files for the September 2020 snapshot in `data/raw/`, unchanged. The census
  file includes the contact details of carriers, as FMCSA publishes them.
- The saved predictions of the test sets.
- `--from-source`, which makes the table from the federal files.

## [0.1.0] - 2026-12-14

First public release.

### Added

- A point-in-time table of 34,212 carriers from September 2020 FMCSA census, safety and crash data.
  It has a label for crashes in the next 12 months.
- 68 features, each with an explanation in a dictionary.
- A benchmark of LimiX-2, LightGBM, XGBoost, logistic regression and a fleet size baseline. It has an
  AUC that removes the effect of size, paired bootstrap intervals and a feature block test.
- Saved results for a random split of the 2020 snapshot.
- A tutorial, a dataset guide, a methodology page, a LimiX-2 setup guide and two example scripts.
