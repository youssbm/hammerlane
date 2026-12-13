# Tutorial: from raw federal files to a crash model

This walks through the whole project: the question, the data, what gets predicted and how to read the
answer. No insurance background is needed.

1. [The question](#1-the-question)
2. [Set up](#2-set-up)
3. [The data](#3-the-data)
4. [Meet the three datasets](#4-meet-the-three-datasets)
5. [What exactly is predicted](#5-what-exactly-is-predicted)
6. [Look at the data](#6-look-at-the-data)
7. [One carrier, step by step](#7-one-carrier-step-by-step)
8. [Why fleet size is the trap](#8-why-fleet-size-is-the-trap)
9. [Run the benchmark](#9-run-the-benchmark)
10. [Add your own feature](#10-add-your-own-feature)

## 1. The question

A trucking company (a **carrier**) asks for insurance. The underwriter wants to know how likely it is
to have a serious crash in the coming year, because that drives whether to offer cover and at what
price.

Hammerlane asks a narrower question that public data can answer:

> Using only what was known on a given date, will this carrier have at least one **recordable crash**
> in the following 12 months?

A crash is *recordable* under federal rules when it involves a truck or bus and someone dies, someone
is taken away for medical treatment, or a vehicle has to be towed.

This predicts **crashes, not insurance losses**. There are no claims or premiums in the data.

## 2. Set up

You need Python 3.10 or newer.

```bash
git clone https://github.com/youssbm/hammerlane
cd hammerlane
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -e ".[trees,dev]"
```

Run every command below from the repository folder.

## 3. The data

You already have it. [`data/benchmark/`](../data/benchmark/README.md) holds the 34,212 carriers this
project models, without names, contact details or real USDOT numbers.

If you want to check it against the original federal files:

```bash
python -m hammerlane download
```

This fetches two archived files for September 2020 (about 83 MB), checks them against pinned
checksums, and pulls the matching crash records from the public FMCSA API. It ends with:

```text
FMCSA_CENSUS1_2020Sep.zip: sha256 ca6eaa02... (verified)
SMS_AB_PassProperty_2020Sep.zip: sha256 66fe9ee5... (verified)
2020-09: 34212 carriers, 13.8% crashed between 2020-10-01 and 2021-09-30
```

The downloads land in `data/raw/`, which git ignores.

## 4. Meet the three datasets

Each carrier has a **USDOT number**, which joins the three sources.

| Dataset | One row is | What it says | Example fields |
|---|---|---|---|
| **Census** | A registered carrier | Who they are and how big | fleet size, drivers, mileage, registration date |
| **Safety (SMS)** | A carrier with inspection history | What roadside inspectors found over 24 months | inspections, violations, out-of-service orders |
| **Crash File** | One vehicle in one crash | What happened and when | date, deaths, injuries, towed away |

A made-up carrier would look like this across the three:

```text
Census       USDOT 1234567   4 power units, 6 drivers, 320,000 miles, registered 2013
Safety       USDOT 1234567   10 inspections, 3 with unsafe driving, 3 vehicles taken out of service
Crash File   USDOT 1234567   2020-08-10  1 injury
             USDOT 1234567   2019-05-02  tow-away
```

The full field list and the traps in these files are in the [dataset guide](datasets.md).

## 5. What exactly is predicted

![Features use only what was known before 25 September 2020, the snapshot date. The label is any recordable crash from 1 October 2020 to 30 September 2021](assets/timeline.png)

- **One row** is one carrier with at least one roadside inspection in the 24 months before the
  snapshot.
- **The label** is `1` if it has any recordable crash in the label year, otherwise `0`.
- **The sample** is every carrier whose USDOT number ends in 7, about 10% of them. `--all` uses all.
- **The base rate** is 13.8%: that share of carriers crashed. A useful model has to do better than
  guessing 13.8% for everyone.

The rule that matters most is **point in time**: a feature may only use what was knowable on the
snapshot date. Crash records can reach the federal system months late. About 1 in 8 crashes from
January to September 2020 were entered after 25 September, so the features leave them out. Counting
them would let the model see information an underwriter did not have.

## 6. Look at the data

```bash
python examples/explore_data.py
```

It prints aggregates only:

```text
34,212 carriers, 55 columns, snapshot 2020-09-25
The 13 peer features are added later, fitted on training rows only.
Label: any recordable crash from 2020-10-01 to 2021-09-30: 13.8%

By fleet size
         0-1   13,084 carriers    4.8% crashed
         2-5   12,284 carriers   10.0% crashed
        6-20    6,273 carriers   23.4% crashed
      21-100    2,127 carriers   48.5% crashed
    over 100      444 carriers   79.5% crashed

By crashes in the year before
           0   29,905 carriers    9.7% crashed
           1    3,049 carriers   30.5% crashed
           2      663 carriers   56.0% crashed
          3+      595 carriers   85.2% crashed
```

Both matter a lot, and they are tangled: bigger fleets drive more miles, so they collect more crashes.

## 7. One carrier, step by step

Raw counts are hard to compare. Three violations in 10 inspections is worse than three in 100. The
project turns counts into features such as ratios and recency-weighted crash scores. Try it on an
invented carrier, with no download:

```bash
python examples/one_carrier.py
```

Part of the output:

```text
  inspections_per_unit   2.50     10 inspections / 4 trucks
  vehicle_oos_rate       0.38     3 of 8 vehicle inspections put a vehicle out of service
  unsafe_driv_rate       0.30     3 of 10 inspections found unsafe driving
  crashes_0_6m           1.00
  days_since_crash      46.00
  weighted_crashes       7.00     recent injury crash 3 x 2, older tow-away 1 x 1
```

(The explanations on the right are added here.) The [feature dictionary](features.md) describes all
68 features.

A third block compares each carrier with fleets of a similar size. It needs a group of carriers to
compare against, so it is fitted on the training rows during a run. This matters for small carriers:
one crash in one truck is weak evidence, so its crash rate is pulled toward the rate of similar
carriers until there is more data.

## 8. Why fleet size is the trap

A model that knows **only the number of trucks** reaches a ROC AUC of 0.76. AUC is the chance the
model ranks a carrier that crashed above one that did not; 0.5 is a coin toss. 0.76 sounds good, but
an underwriter already knows how big the fleet is.

So the benchmark reports two numbers:

| Metric | Question it answers |
|---|---|
| `roc_auc` | How well are all carriers ranked? |
| `within_band_auc` | How well are carriers ranked **against others of a similar size**? |

The second is the one to watch. Fleet size alone scores 0.56 on it, close to a coin toss, while the
full models reach about 0.69.

## 9. Run the benchmark

Start with two quick models and send the output to a folder of your own, so the published results in
`benchmarks/results/` stay as they are:

```bash
python -m hammerlane benchmark --models size_only logistic lightgbm --out runs/first
```

Then open `runs/first/summary.md`. The columns are explained in
[benchmarks/README.md](../benchmarks/README.md), and the test design in the
[methodology](methodology.md).

Two rows appear for most models:

- `same_context`: trained on 5,000 carriers, the same rows the foundation model gets.
- `all_rows`: trained on all 29,212 other carriers, which is how you would really use it.

To include LimiX-2, follow the [LimiX guide](limix.md).

## 10. Add your own feature

Say you want violations per driver.

1. Declare it in `SPECS` in [`hammerlane/engineering.py`](../hammerlane/engineering.py), with its
   formula and a plain sentence saying what it tells you.
2. Compute it in `rate_features` in the same file.
3. Rebuild the dictionary: `python scripts/make_feature_docs.py`
4. Run the tests: `python -m pytest -q`
5. Judge the block: `python -m hammerlane ablation --out runs/ablation`

One caution: decide what to add **before** you look at test scores. Adding and dropping features until
the score goes up fits the test set, and the gain disappears on new data.
