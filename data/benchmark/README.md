# The benchmark data

The data behind the same-year results: 34,212 US motor carriers, as known on 25 September 2020. The
next-year test reads the [original files](../README.md) for October 2021.

| File | Rows | Contents |
|---|---:|---|
| `modelling_table.csv.gz` | 34,212 carriers | The finished table: `carrier_id`, 55 features and the label `crash_next_12m` |
| `census.csv.gz` | 34,212 carriers | Nine fields of the federal registration file |
| `safety.csv.gz` | 34,212 carriers | The 21 columns of the safety (inspection) file |
| `crashes_year_before.csv.gz` | carriers with a crash | Crash count in the year before the snapshot, as on file then |
| `crashes_label_year.csv.gz` | carriers with a crash | Crash count from October 2020 to September 2021 |
| `crash_records.csv.gz` | 49,146 crashes | Date, deaths, injuries and hazardous material release, five years back |
| `meta.json` | | Snapshot, sample, and checksums of the source files |

Load the finished table with pandas:

```python
import pandas as pd

table = pd.read_csv("data/benchmark/modelling_table.csv.gz", index_col="carrier_id")
```

The other 13 features of the full set of 68 compare a carrier with similar-sized fleets. They are
fitted on training rows during a run, so they are not columns of this table. Every column is
explained in the [feature dictionary](../../docs/features.md).

## What is left out

- **Names, addresses, telephone numbers and email addresses.** The original census file has them; these
  tables do not.
- **Real USDOT and crash report numbers.** `carrier_id` and `DOT_NUMBER` are made up. They keep the
  original order, so splits and results are unchanged.
- **Carriers outside the sample** or without an inspection.

These tables are not anonymous: the [original files](../README.md) are in this repository too, so a
row can be matched back to its carrier. Do not use this data to make decisions about real companies.

## Source and terms

| Source | From |
|---|---|
| Census and safety files, September 2020 | Federal Motor Carrier Safety Administration (FMCSA), copied from the Internet Archive |
| Crash File, fetched December 2026 | [data.transportation.gov](https://data.transportation.gov/d/aayw-vxb3) |

The federal data portal states no licence for these datasets. The Apache-2.0 licence of this
repository covers the code, not the data. Check the terms yourself before reusing it.

## Rebuild it from the sources

```bash
python scripts/make_benchmark_data.py
```
