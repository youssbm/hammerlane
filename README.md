![Hammerlane: pixel-art trucks on a night road go below a scanner that gives each truck a low, medium or high crash risk](docs/assets/banner.gif)

# Hammerlane

[![CI](https://github.com/youssbm/hammerlane/actions/workflows/ci.yml/badge.svg)](https://github.com/youssbm/hammerlane/actions/workflows/ci.yml)
[![Code license](https://img.shields.io/badge/code-Apache--2.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)

**Which trucking carriers will crash next year?** Hammerlane is an open benchmark. It compares a
tabular foundation model with classic machine learning on public US federal data.

It is difficult to insure commercial trucking. Much of the carrier risk data that an underwriter uses
comes from closed, paid software. Hammerlane is an open version of the main question, and you can
repeat it. Its test design makes sure that the fleet size does not do all the work.

> **Are you new?** Start with the [tutorial](docs/tutorial.md). It explains the datasets, the
> prediction and the results. No insurance knowledge is necessary.

![The census, roadside inspections and the Crash File give 68 features with the data on 25 September 2020. LimiX-2, XGBoost, LightGBM and logistic regression use them to give the probability of a crash from October 2020 to September 2021](docs/assets/pipeline.png)

## The prediction

| | |
|---|---|
| **Unit** | One carrier with one or more roadside inspections in the 24 months before the snapshot |
| **Label** | A federally recordable crash in the 12 months that start in the month after the snapshot |
| **Snapshot** | September 2020 (census data run of 25 September 2020) |
| **Sample** | USDOT numbers that end in 7 (approximately 10%): 34,212 carriers |
| **Crash rate** | 13.8% of the carriers crashed |

The models predict **crashes, not insurance losses**. The data has no claims and no premiums.

## The data

| Source | Contents | Origin |
|---|---|---|
| Census snapshot | Fleet size, drivers, mileage, years in the register, type of operation | Archived FMCSA file |
| Safety snapshot | Inspections and violations in five categories for 24 months | Archived FMCSA file |
| Crash File | Crash history and the label | [data.transportation.gov](https://data.transportation.gov/d/aayw-vxb3) |

**The data is in the repository.**

- [`data/benchmark/`](data/benchmark/README.md) has the complete table of 34,212 carriers.
- [`data/raw/`](data/README.md) has the original federal files.

The original census files include the contact details of carriers. Read the
[rules for these files](data/README.md#contact-details-in-the-census-files) before you use them.
Refer also to the [dataset guide](docs/datasets.md).

## Engineered features

We selected three feature blocks from published work before we tested them. The
[feature dictionary](docs/features.md) explains all 68 features.

| Set | Features | Contents |
|---|---:|---|
| `base` | 29 | Census fields, the FMCSA safety summary, the number of crashes in the last year |
| `rates` | 45 | `base` plus ratios for each vehicle, driver and inspection |
| `history` | 39 | `base` plus five years of crashes, with weights for age and severity |
| `peers` | 42 | `base` plus adjusted rates and positions among fleets of a similar size |
| `all` | 68 | All features |

The table shows the change from `base`. It uses all 34,212 carriers, 5 folds and 95% bootstrap
intervals ([full table](benchmarks/results/ablation.md)).

| Model | `all`: AUC | `all`: AUC within fleet size |
|---|---|---|
| Logistic regression | +0.0052 (+0.0030 to +0.0072) | +0.0097 (+0.0055 to +0.0137) |
| LightGBM | +0.0030 (+0.0016 to +0.0044) | +0.0050 (+0.0019 to +0.0080) |
| XGBoost | +0.0030 (+0.0018 to +0.0045) | +0.0048 (+0.0020 to +0.0080) |

The increase is real but small. The longer crash history causes most of it.

## Results

**With the same 5,000 rows, LimiX-2 has a higher score than each classic model. Boosted trees that
learn from all 29,212 rows get an equal score.**

Each value is the mean of three random splits of 5,000 test carriers, with all 68 features.

| Model | Training rows | AUC | AUC within fleet size | PR-AUC | Fit and predict |
|---|---:|---:|---:|---:|---:|
| **LimiX-2** | 5,000 | **0.8061** | **0.6869** | 0.5231 | approximately 18 min |
| XGBoost | 5,000 | 0.7979 | 0.6723 | 0.5117 | 1 s |
| LightGBM | 5,000 | 0.7955 | 0.6704 | 0.5065 | 1 s |
| Logistic regression | 5,000 | 0.7948 | 0.6695 | 0.5100 | less than 1 s |
| XGBoost | 29,212 | 0.8074 | 0.6877 | 0.5257 | 1 s |
| LightGBM | 29,212 | 0.8069 | 0.6868 | 0.5259 | 1 s |
| Logistic regression | 29,212 | 0.8045 | 0.6857 | 0.5220 | less than 1 s |
| Fleet size only | 29,212 | 0.7633 | 0.5625 | 0.4138 | less than 1 s |

The next table shows the AUC of LimiX minus the AUC of a classic model. Both use the same test
carriers. The intervals are 95% bootstrap intervals.

| Against | `base`, 29 features | `all`, 68 features |
|---|---|---|
| XGBoost, 5,000 rows | +0.0097 (+0.0067 to +0.0128) | +0.0083 (+0.0051 to +0.0113) |
| LightGBM, 5,000 rows | +0.0117 (+0.0083 to +0.0153) | +0.0106 (+0.0071 to +0.0144) |
| XGBoost, 29,212 rows | +0.0001 (-0.0030 to +0.0033) | -0.0013 (-0.0041 to +0.0016) |
| LightGBM, 29,212 rows | +0.0005 (-0.0027 to +0.0037) | -0.0007 (-0.0038 to +0.0022) |

The engineered features also helped LimiX. Its AUC increased from 0.8026 to 0.8061, a change of
+0.0036 (+0.0010 to +0.0062). Its change within fleet size is +0.0030 (-0.0021 to +0.0081). With
5,000 test rows, chance can explain this change.

### One year later

**The models keep their performance.** In this test, they learn from September 2020. We test them on
5,000 carriers with the data of October 2021. They predict crashes from November 2021 to October
2022.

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

- **Chance can explain all score changes.** Within fleet size, each model had a score that was 0.008
  to 0.019 lower. But each 95% interval includes zero
  ([changes](benchmarks/results/time_split/change.md)).
- **The order of the models is the same.** With 5,000 rows, LimiX is better than XGBoost (+0.0067,
  +0.0035 to +0.0099). Against XGBoost with all rows, it is equal (-0.0005, -0.0037 to +0.0027).
- **There is one difference.** It is not clear that the engineered features still help LimiX
  (+0.0018, -0.0009 to +0.0045).

This test goes only one year forward. 73% of the carriers in the 2021 data were also in the 2020
data. Thus it tests a new period more than new companies.

### How to read the results

- **AUC within fleet size** compares each carrier only with carriers of a similar size. It is the most
  important number, because the fleet size alone gives a good order.
- LimiX used **1 of its 32 ensemble pipelines**, on a CPU with no GPU. Its best accuracy and speed can
  be higher.
- We did not tune a model.
- The intervals show the effect of the test carriers. They do not show the effect of the training
  rows.

Full tables:

- [All models and feature sets](benchmarks/results/summary.md)
- [Paired differences](benchmarks/results/comparisons.md)
- [How to read the files](benchmarks/README.md)

## Quick start

Python 3.10 or newer is necessary.

```bash
git clone https://github.com/youssbm/hammerlane
cd hammerlane
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -e ".[trees,dev]"
```

Then run these commands:

```bash
python examples/one_carrier.py       # features for an invented carrier, no download
python examples/explore_data.py      # which carriers crash, and a first model
python -m hammerlane benchmark --models size_only logistic lightgbm xgboost --out runs/first
python -m hammerlane benchmark --test-snapshot 2021-10 --models size_only xgboost --out runs/later
```

No download occurs, because the data is in the repository.

| Option or command | Function |
|---|---|
| `--from-source` | Makes the table again from the original files |
| `--all` | Uses all carriers, not the 10% sample, and downloads more crash records |
| `--features base all` | Selects the feature sets |
| `--resume` | Continues a stopped run |
| `--out` | Selects the results folder |
| `python -m hammerlane ablation` | Does the feature block test again |

**Caution:** If you do not use `--out`, the run overwrites the published results in
`benchmarks/results/`.

## LimiX-2: download from Hugging Face

LimiX-2 is optional. The code comes from GitHub. The weights (1.6 GB) come from
[stable-ai/LimiX-2-1016](https://huggingface.co/stable-ai/LimiX-2-1016) on Hugging Face. **Python
3.12 or newer** is necessary. The weights are for **non-commercial use only**.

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

Then `python -m hammerlane benchmark --out runs/full` includes LimiX. On a CPU, this run is much
longer than one hour.

The [LimiX guide](docs/limix.md) tells you about:

- the Hugging Face command line tool
- the checksum
- a test run of 25 seconds
- problems and solutions.

## Documentation

| Guide | Contents |
|---|---|
| [Tutorial](docs/tutorial.md) | The question, the datasets, the prediction and practical steps |
| [Dataset guide](docs/datasets.md) | Source fields, known problems, personal data, terms |
| [Feature dictionary](docs/features.md) | All 68 features, with meaning and calculation |
| [Methodology](docs/methodology.md) | Models, splits, metrics, uncertainty, limits |
| [LimiX-2](docs/limix.md) | How to download, set up and run the foundation model |
| [Results guide](benchmarks/README.md) | The contents of each result file |

The [documentation index](docs/README.md) also shows the parts of the code.

## Limitations

- **Crashes, not losses.** The data has no claims and no premiums.
- **Two years only.** The main results use a random split of one year. That year includes the pandemic.
  The time test goes only one year forward.
- **Exposure.** The number of inspections shows how much a carrier drives. Thus some of the advantage
  over fleet size can come from exposure and not from safety behavior.
- **Coverage.** Approximately 31% of the carriers that crashed in the label year had no inspection on
  file. The models do not give them a score.
- **Fault.** The data counts a recordable crash if the carrier did not cause it.
- **No calibration.** The scores are not calibrated to the data of an insurer. Do not use them to make
  decisions about real companies.

## Future work

These are ideas. They are not promises.

- Time tests on more and later snapshots.
- Probability calibration.
- Other tabular foundation models.
- Point-in-time features from insurance filings and operating authority history.
- A run on all carriers, not the 10% sample.

## How to contribute

Contributions are welcome.

- Read [CONTRIBUTING.md](CONTRIBUTING.md) and the [code of conduct](CODE_OF_CONDUCT.md).
- Obey the rules in [AGENTS.md](AGENTS.md). They keep the results honest.
- Report security problems as [SECURITY.md](SECURITY.md) tells you.
- The [changelog](CHANGELOG.md) lists the changes.

This project writes its text in ASD-STE100 Simplified Technical English.

## Citation

```bibtex
@software{hammerlane2026,
  title   = {Hammerlane: trucking crash risk with tabular foundation models and classic machine learning},
  author  = {Ben Mahmoud, Youssef},
  year    = {2026},
  version = {0.4.0},
  url     = {https://github.com/youssbm/hammerlane}
}
```

If you use LimiX-2, cite it also, as its model card tells you.

## License

- **Code:** [Apache-2.0](LICENSE).
- **Data:** the data in `data/` has different terms. The Apache-2.0 license does not include it. Refer
  to [terms of use](docs/datasets.md#terms-of-use).
- **LimiX-2 weights:** the StableAI LimiX Non-Commercial License v1.0 applies. The repository does not
  include the weights.

## Project owner

**Youssef Ben Mahmoud** ([@youssbm](https://github.com/youssbm)) is the owner of Hammerlane.
