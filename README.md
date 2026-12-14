![Hammerlane: pixel-art trucks on a night highway pass under a scanner that tags each one low, medium or high crash risk](docs/assets/banner.gif)

# Hammerlane

[![CI](https://github.com/youssbm/hammerlane/actions/workflows/ci.yml/badge.svg)](https://github.com/youssbm/hammerlane/actions/workflows/ci.yml)
[![Code licence](https://img.shields.io/badge/code-Apache--2.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)

**Which trucking carriers will crash next year?** An open benchmark of a tabular foundation model
against classic machine learning, built on public US federal data.

Commercial trucking is a hard line to insure, and much of the carrier risk data an underwriter uses is
sold as closed software. Hammerlane is an open, reproducible version of the core question, with a test
design that stops fleet size from doing all the work.

> **New here?** Start with the [tutorial](docs/tutorial.md). It explains the datasets, what is
> predicted and how to read the results, with no insurance background needed.

![Census, roadside inspections and the Crash File become 68 features as known on 25 September 2020, which LimiX-2, XGBoost, LightGBM and logistic regression turn into the probability of a crash from October 2020 to September 2021](docs/assets/pipeline.png)

## What it predicts

| | |
|---|---|
| **Unit** | One carrier with at least one roadside inspection in the 24 months before the snapshot |
| **Label** | A federally recordable crash in the 12 months starting the month after the snapshot |
| **Snapshot** | September 2020 (census data run of 25 September 2020) |
| **Sample** | USDOT numbers ending in 7 (about 10%): 34,212 carriers |
| **Base rate** | 13.8% crashed |

It predicts **crashes, not insurance losses**: there are no claims or premiums in the data.

## The data

| Source | Gives | From |
|---|---|---|
| Census snapshot | Fleet size, drivers, mileage, years registered, type of operation | Archived FMCSA file |
| Safety snapshot | Inspections and violations in five categories over 24 months | Archived FMCSA file |
| Crash File | Crash history and the label | [data.transportation.gov](https://data.transportation.gov/d/aayw-vxb3) |

**The data is in the repository.** [`data/benchmark/`](data/benchmark/README.md) has the finished
table of 34,212 carriers, and [`data/raw/`](data/README.md) has the original federal files. The
original census files include carriers' contact details; please read the
[notes on using them](data/README.md#contact-details-in-the-census-files). See also the
[dataset guide](docs/datasets.md).

## Feature engineering

Three blocks were chosen from published work before any of them was tested. The
[feature dictionary](docs/features.md) explains all 68 features in plain words.

| Set | Features | What it holds |
|---|---:|---|
| `base` | 29 | Census fields, FMCSA safety summary, last year's crash count |
| `rates` | 45 | `base` plus ratios per truck, driver and inspection |
| `history` | 39 | `base` plus five years of crashes, weighted by recency and severity |
| `peers` | 42 | `base` plus credibility-shrunk rates and ranks among similar-sized fleets |
| `all` | 68 | Everything |

Change against `base`, all 34,212 carriers, 5-fold, 95% bootstrap intervals
([full table](benchmarks/results/ablation.md)):

| Model | `all`: AUC | `all`: AUC within fleet size |
|---|---|---|
| Logistic regression | +0.0052 (+0.0030 to +0.0072) | +0.0097 (+0.0055 to +0.0137) |
| LightGBM | +0.0030 (+0.0016 to +0.0044) | +0.0050 (+0.0019 to +0.0080) |
| XGBoost | +0.0030 (+0.0018 to +0.0045) | +0.0048 (+0.0020 to +0.0080) |

The gain is real but small, and the longer crash history accounts for most of it.

## Results

**LimiX-2 beats every classic model given the same 5,000 rows. Boosted trees trained on all 29,212
rows draw level with it.**

Means of three random splits of 5,000 test carriers, with all 68 features:

| Model | Training rows | AUC | AUC within fleet size | PR-AUC | Fit and predict |
|---|---:|---:|---:|---:|---:|
| **LimiX-2** | 5,000 | **0.8061** | **0.6869** | 0.5231 | about 18 min |
| XGBoost | 5,000 | 0.7979 | 0.6723 | 0.5117 | 1 s |
| LightGBM | 5,000 | 0.7955 | 0.6704 | 0.5065 | 1 s |
| Logistic regression | 5,000 | 0.7948 | 0.6695 | 0.5100 | under 1 s |
| XGBoost | 29,212 | 0.8074 | 0.6877 | 0.5257 | 1 s |
| LightGBM | 29,212 | 0.8069 | 0.6868 | 0.5259 | 1 s |
| Logistic regression | 29,212 | 0.8045 | 0.6857 | 0.5220 | under 1 s |
| Fleet size only | 29,212 | 0.7633 | 0.5625 | 0.4138 | under 1 s |

LimiX minus the classic model on the same test carriers, AUC with 95% bootstrap intervals:

| Against | `base`, 29 features | `all`, 68 features |
|---|---|---|
| XGBoost, 5,000 rows | +0.0097 (+0.0067 to +0.0128) | +0.0083 (+0.0051 to +0.0113) |
| LightGBM, 5,000 rows | +0.0117 (+0.0083 to +0.0153) | +0.0106 (+0.0071 to +0.0144) |
| XGBoost, 29,212 rows | +0.0001 (-0.0030 to +0.0033) | -0.0013 (-0.0041 to +0.0016) |
| LightGBM, 29,212 rows | +0.0005 (-0.0027 to +0.0037) | -0.0007 (-0.0038 to +0.0022) |

The engineered features also helped LimiX: AUC 0.8026 to 0.8061, or +0.0036 (+0.0010 to +0.0062).
Its change within fleet size, +0.0030 (-0.0021 to +0.0081), is too small to tell from noise on 5,000
test rows.

### A year later

**The models hold up.** Here they learn from September 2020 and are tested on 5,000 carriers as
known in October 2021, predicting crashes from November 2021 to October 2022.

| Model | Training rows | AUC | AUC within fleet size | AUC in the same-year test |
|---|---:|---:|---:|---:|
| **LimiX-2** | 5,000 | **0.8023** | **0.6716** | 0.8061 |
| XGBoost | 5,000 | 0.7956 | 0.6611 | 0.7979 |
| LightGBM | 5,000 | 0.7926 | 0.6574 | 0.7955 |
| Logistic regression | 5,000 | 0.7932 | 0.6616 | 0.7948 |
| XGBoost | 34,212 | 0.8028 | 0.6689 | 0.8074 |
| LightGBM | 34,212 | 0.8025 | 0.6680 | 0.8069 |
| Logistic regression | 34,212 | 0.8012 | 0.6670 | 0.8045 |
| Fleet size only | 34,212 | 0.7667 | 0.5594 | 0.7633 |

- **No score changed by more than chance could explain.** Within fleet size every model scored 0.008
  to 0.019 lower, but each 95% interval includes zero ([changes](benchmarks/results/time_split/change.md)).
- **The ranking is the same.** LimiX beats XGBoost given 5,000 rows (+0.0067, +0.0035 to +0.0099)
  and draws level with it trained on every row (-0.0005, -0.0037 to +0.0027).
- **One difference:** the engineered features no longer clearly help LimiX (+0.0018, -0.0009 to
  +0.0045).

It is a single step forward in time, and 73% of the carriers in the 2021 pool were also in the 2020
one, so this tests a new period more than new companies.

How to read this:

- **AUC within fleet size** compares carriers only with others of a similar size. It is the number to
  watch: fleet size alone ranks carriers well overall.
- LimiX ran as **1 of its 32 ensemble pipelines**, on a CPU with no GPU. These are not its best-case
  accuracy or speed.
- No model was tuned.
- The intervals reflect which carriers were tested, not which rows each model trained on.

Full tables: [all models and feature sets](benchmarks/results/summary.md),
[paired differences](benchmarks/results/comparisons.md),
[how to read them](benchmarks/README.md).

## Quick start

Requires Python 3.10 or newer.

```bash
git clone https://github.com/youssbm/hammerlane
cd hammerlane
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -e ".[trees,dev]"
```

Then:

```bash
python examples/one_carrier.py       # features for an invented carrier, no download
python examples/explore_data.py      # who crashes, and a first model
python -m hammerlane benchmark --models size_only logistic lightgbm xgboost --out runs/first
python -m hammerlane benchmark --test-snapshot 2021-10 --models size_only xgboost --out runs/later
```

Nothing is downloaded: the data ships with the repository. `--from-source` rebuilds it from the
original files. `--all` uses every carrier instead of the 10% sample and fetches more crash records.
`--features base all` picks feature sets,
`--resume` continues a stopped run, and `python -m hammerlane ablation` reruns the feature block test.
Without `--out`, results are written over the published ones in `benchmarks/results/`.

## LimiX-2: download from Hugging Face

LimiX-2 is optional. The code comes from GitHub and the weights (1.6 GB) from
[stable-ai/LimiX-2-1016](https://huggingface.co/stable-ai/LimiX-2-1016) on Hugging Face. It needs
**Python 3.12 or newer**, and the weights are **non-commercial**.

macOS and Linux:

```bash
git clone https://github.com/limix-ldm-ai/LimiX
git -C LimiX checkout a917fa0
python -m pip install -e LimiX
mkdir -p models
curl -L -o models/LimiX-2-1016.ckpt https://huggingface.co/stable-ai/LimiX-2-1016/resolve/bbbf26c5316c6f2f7a994063447ab3deaedc8ec5/LimiX-2-1016.ckpt
export LIMIX_MODEL_PATH=$PWD/models/LimiX-2-1016.ckpt
export LIMIX_SRC=$PWD/LimiX
```

Windows PowerShell:

```powershell
git clone https://github.com/limix-ldm-ai/LimiX
git -C LimiX checkout a917fa0
python -m pip install -e LimiX
New-Item -ItemType Directory -Force models | Out-Null
curl.exe -L -o models\LimiX-2-1016.ckpt https://huggingface.co/stable-ai/LimiX-2-1016/resolve/bbbf26c5316c6f2f7a994063447ab3deaedc8ec5/LimiX-2-1016.ckpt
$env:LIMIX_MODEL_PATH = "$PWD\models\LimiX-2-1016.ckpt"
$env:LIMIX_SRC = "$PWD\LimiX"
```

Then `python -m hammerlane benchmark --out runs/full` includes LimiX. On a CPU that takes well over an
hour. The [LimiX guide](docs/limix.md) covers the Hugging Face command line tool, checksum, a
25-second test run and troubleshooting.

## Documentation

| Guide | What it covers |
|---|---|
| [Tutorial](docs/tutorial.md) | The question, the datasets, what is predicted, hands on |
| [Dataset guide](docs/datasets.md) | Source fields, known problems, personal data, terms |
| [Feature dictionary](docs/features.md) | All 68 features, in plain words and as formulas |
| [Methodology](docs/methodology.md) | Models, splits, metrics, uncertainty, limits |
| [LimiX-2](docs/limix.md) | Download, set up and run the foundation model |
| [Results guide](benchmarks/README.md) | What each result file holds |

The [documentation index](docs/README.md) also maps the code.

## Limitations

- **Crashes, not losses.** No claims or premium data.
- **Two years only.** The main results use a random split of one year, which overlaps the pandemic,
  and stability over time is tested one year forward.
- **Exposure.** Inspection counts partly reflect how much a carrier drives, so some of the lift over
  fleet size may be exposure and not safety behaviour.
- **Coverage.** About 31% of carriers that crashed in the label year had no inspection on file and are
  outside the scored population.
- **Fault.** A recordable crash is counted whether or not the carrier caused it.
- **Scores are not calibrated to any insurer's book** and are not a basis for decisions about real
  companies.

## Roadmap

Ideas, not promises:

- Time tests on more, and later, snapshots.
- Probability calibration.
- Other tabular foundation models beside LimiX-2.
- Insurance filing and operating-authority history as point-in-time features.
- A run on every carrier instead of the 10% sample.

## Contributing

Contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) and the
[code of conduct](CODE_OF_CONDUCT.md). The rules that keep results honest are in
[AGENTS.md](AGENTS.md). Report security problems as described in [SECURITY.md](SECURITY.md). Changes
are listed in the [changelog](CHANGELOG.md).

## Citation

```bibtex
@software{hammerlane2026,
  title   = {Hammerlane: trucking crash risk with tabular foundation models and classic machine learning},
  author  = {Ben Mahmoud, Youssef},
  year    = {2026},
  version = {0.2.0},
  url     = {https://github.com/youssbm/hammerlane}
}
```

If you use LimiX-2, also cite it as its model card asks.

## Licence

Code: [Apache-2.0](LICENSE). The data in `data/benchmark/` is not covered by it and keeps its own
terms, described in the [dataset guide](docs/datasets.md#terms-of-use). LimiX-2 weights are under the StableAI LimiX
Non-Commercial License v1.0 and are not included.

## Project owner

Hammerlane is owned by **Youssef Ben Mahmoud** ([@youssbm](https://github.com/youssbm)).
