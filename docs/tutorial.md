# Tutorial: from federal files to a crash model

This tutorial shows the full project: the question, the data, the prediction and the results. No
insurance knowledge is necessary.

1. [The question](#1-the-question)
2. [Setup](#2-setup)
3. [The data](#3-the-data)
4. [The three datasets](#4-the-three-datasets)
5. [The prediction](#5-the-prediction)
6. [Look at the data](#6-look-at-the-data)
7. [One carrier, step by step](#7-one-carrier-step-by-step)
8. [The problem with fleet size](#8-the-problem-with-fleet-size)
9. [Run the benchmark](#9-run-the-benchmark)
10. [Add your feature](#10-add-your-feature)

## 1. The question

A trucking company (a **carrier**) asks for insurance. The underwriter must know the probability of a
serious crash in the next year. This probability controls the decision to insure the carrier and the
price.

Hammerlane asks a smaller question that public data can answer:

> With only the data of a given date, will this carrier have one or more **recordable crashes** in the
> next 12 months?

Federal rules make a crash *recordable* if a truck or bus is in it and one of these occurs:

- A person dies.
- A person goes to a medical center for treatment.
- A vehicle must be towed away.

The models predict **crashes, not insurance losses**. The data has no claims and no premiums.

## 2. Setup

Python 3.10 or newer is necessary.

```bash
git clone https://github.com/youssbm/hammerlane
cd hammerlane
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -e ".[trees,dev]"
```

Run all the commands from the repository folder.

## 3. The data

You have the data. [`data/benchmark/`](../data/benchmark/README.md) has the 34,212 carriers that this
project uses. The original federal files are in [`data/raw/`](../data/README.md).

To check the original files and make the table from them again, run:

```bash
python -m hammerlane download
```

The command compares the two archived files with stored checksums. It downloads only the files that
are not there. The last lines are:

```text
FMCSA_CENSUS1_2020Sep.zip: sha256 ca6eaa02... (verified)
SMS_AB_PassProperty_2020Sep.zip: sha256 66fe9ee5... (verified)
2020-09: 34212 carriers, 13.8% crashed between 2020-10-01 and 2021-09-30
```

The census file includes the contact details of carriers. The code never reads them. Do not use them.

## 4. The three datasets

Each carrier has a **USDOT number**. This number connects the three sources.

| Dataset | One row | Contents | Examples of fields |
|---|---|---|---|
| **Census** | A registered carrier | The carrier and its size | fleet size, drivers, mileage, registration date |
| **Safety (SMS)** | A carrier with inspections | What roadside inspectors found in 24 months | inspections, violations, out-of-service orders |
| **Crash File** | One vehicle in one crash | The event and its date | date, deaths, injuries, tow-away |

An invented carrier looks like this in the three sources:

```text
Census       USDOT 1234567   4 power units, 6 drivers, 320,000 miles, registered 2013
Safety       USDOT 1234567   10 inspections, 3 with unsafe driving, 3 vehicles put out of service
Crash File   USDOT 1234567   2020-08-10  1 injury
             USDOT 1234567   2019-05-02  tow-away
```

The [dataset guide](datasets.md) lists all the fields and the problems in these files.

## 5. The prediction

![The features use only the data before 25 September 2020, the snapshot date. The label is a recordable crash from 1 October 2020 to 30 September 2021](assets/timeline.png)

- **One row** is one carrier with one or more roadside inspections in the 24 months before the
  snapshot.
- **The label** is `1` if the carrier has a recordable crash in the label year. If not, it is `0`.
- **The sample** is each carrier with a USDOT number that ends in 7, approximately 10% of them.
  `--all` uses all carriers.
- **The crash rate** is 13.8%. A useful model must do better than a value of 13.8% for each carrier.

The most important rule is **point in time**. A feature can use only the data that was available on
the snapshot date.

Crash records can arrive in the federal system months late. From January to September 2020,
approximately 1 in 8 crashes arrived after 25 September. The features do not include them. With them,
the model gets data that an underwriter did not have.

## 6. Look at the data

```bash
python examples/explore_data.py
```

The script shows totals only:

```text
34,212 carriers, 55 columns, snapshot 2020-09-25
The benchmark adds the 13 peer features later. It fits them on training rows only.
Label: a recordable crash from 2020-10-01 to 2021-09-30: 13.8%

By fleet size
         0-1   13,084 carriers    4.8% crashed
         2-5   12,284 carriers   10.0% crashed
        6-20    6,273 carriers   23.4% crashed
      21-100    2,127 carriers   48.5% crashed
    over 100      444 carriers   79.5% crashed

By crashes in the last year
           0   29,905 carriers    9.7% crashed
           1    3,049 carriers   30.5% crashed
           2      663 carriers   56.0% crashed
          3+      595 carriers   85.2% crashed
```

The two values are important, and they are connected. Large fleets drive more miles. Thus they have
more crashes.

## 7. One carrier, step by step

It is difficult to compare counts. Three violations in 10 inspections are worse than three in 100.
The project changes counts into features, such as ratios and weighted crash scores.

Try this with an invented carrier. No download is necessary.

```bash
python examples/one_carrier.py
```

A part of the output, with an explanation on the right:

```text
  inspections_per_vehicle             2.50     10 inspections / 4 trucks
  vehicle_out_of_service_rate         0.38     3 of 8 vehicle inspections put a vehicle out of service
  unsafe_driving_violation_rate       0.30     3 of 10 inspections found unsafe driving
  crashes_0_to_6_months_ago           1.00
  days_since_last_crash              46.00
  weighted_crash_score                7.00     recent injury crash 3 x 2, older tow-away 1 x 1
```

The [feature dictionary](features.md) explains all 68 features.

A third block compares each carrier with fleets of a similar size. A group of carriers is necessary
for this. Thus the benchmark fits this block on the training rows during a run.

This is important for small carriers. One crash with one truck gives very little information. Thus
the crash rate moves toward the rate of similar carriers until there is more data.

## 8. The problem with fleet size

A model that knows **only the number of trucks** gets a ROC AUC of 0.76.

AUC is the probability that the model puts a carrier that crashed above a carrier that did not. A
value of 0.5 is equal to a coin toss. A value of 0.76 looks good, but an underwriter knows the fleet
size already.

Thus the benchmark reports two numbers:

| Metric | Question |
|---|---|
| `roc_auc` | Is the order of all carriers good? |
| `within_band_auc` | Is the order good **among carriers of a similar size**? |

The second number is the most important. Fleet size alone gets 0.56, which is near a coin toss. The
full models get approximately 0.69.

## 9. Run the benchmark

Start with two quick models. Send the output to your folder, to keep the published results unchanged.

```bash
python -m hammerlane benchmark --models size_only logistic lightgbm --out runs/first
```

Then open `runs/first/summary.md`. [benchmarks/README.md](../benchmarks/README.md) explains the
columns. The [methodology](methodology.md) explains the test design.

Most models have two rows:

- `same_context`: the model learns from 5,000 carriers, the same rows that the foundation model gets.
- `all_rows`: the model learns from all 29,212 other carriers. This is its usual use.

To include LimiX-2, obey the [LimiX guide](limix.md).

## 10. Add your feature

For example, you want the number of violations for each driver.

1. Add a declaration to `SPECS` in [`hammerlane/engineering.py`](../hammerlane/engineering.py). Give
   the calculation and one sentence about the meaning.
2. Use a name that tells the reader what the value is, such as `violations_per_driver`.
3. Calculate the feature in `rate_features` in the same file.
4. Make the dictionary again: `python scripts/make_feature_docs.py`
5. Run the tests: `python -m pytest -q`
6. Measure the block: `python -m hammerlane ablation --out runs/ablation`

**Caution:** Make your decision about a feature **before** you look at test scores. If you add and
remove features until the score increases, you fit the test set. Then the increase does not occur on
new data.
