# The benchmark data

This is the data of the same-year results: 34,212 US motor carriers, with the data on 25 September
2020. The next-year test reads the [original files](../README.md) of October 2021.

| File | Rows | Contents |
|---|---:|---|
| `feature_table.csv.gz` | 34,212 carriers | The complete feature table: `carrier_id`, 55 features and the label `crash_in_next_12_months` |
| `census.csv.gz` | 34,212 carriers | Nine fields of the federal registration file |
| `safety.csv.gz` | 34,212 carriers | The 21 columns of the safety (inspection) file |
| `crashes_year_before.csv.gz` | carriers with a crash | Number of crashes in the year before the snapshot, as on file on that date |
| `crashes_label_year.csv.gz` | carriers with a crash | Number of crashes from October 2020 to September 2021 |
| `crash_records.csv.gz` | 49,146 crashes | Date, deaths, injuries and release of hazardous material, for five years |
| `meta.json` | | The snapshot, the sample and the checksums of the source files |

To load the complete table with pandas:

```python
import pandas as pd

table = pd.read_csv("data/benchmark/feature_table.csv.gz", index_col="carrier_id")
```

The full set has 68 features. The other 13 features compare a carrier with fleets of a similar size.
The benchmark fits them on training rows during a run. Thus they are not columns of this table. The
[feature dictionary](../../docs/features.md) explains each column.

The files `census.csv.gz`, `safety.csv.gz` and the crash files keep the column names of the federal
sources.

## Removed data

- **Names, addresses, telephone numbers and email addresses.** The original census file has them.
  These tables do not.
- **Real USDOT numbers and crash report numbers.** `carrier_id` and `DOT_NUMBER` are made up. They keep
  the original order. Thus the splits and results do not change.
- **Carriers that are not in the sample**, or that have no inspection.

These tables are not anonymous. The [original files](../README.md) are also in this repository. Thus a
person can connect a row with its carrier. Do not use this data to make decisions about real companies.

## Source and terms

| Source | Origin |
|---|---|
| Census and safety files, September 2020 | Federal Motor Carrier Safety Administration (FMCSA), copied from the Internet Archive |
| Crash File, downloaded in December 2026 | [data.transportation.gov](https://data.transportation.gov/d/aayw-vxb3) |

The federal data portal gives no license for these datasets. The Apache-2.0 license of this repository
is for the code, not the data. Check the terms before you use the data again.

## Make the data again from the sources

```bash
python scripts/make_benchmark_data.py
```
