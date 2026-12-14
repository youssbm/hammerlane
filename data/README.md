# Data

| Folder | Contents |
|---|---|
| [`raw/`](#original-files) | The original federal files of the two published snapshots, unchanged |
| [`benchmark/`](benchmark/README.md) | The same data, with only the parts that the project reads |

No download is necessary.

## Original files

| File in `data/raw/` | Contents |
|---|---|
| `FMCSA_CENSUS1_2020Sep.zip` | All registered carriers, September 2020: 1,725,423 rows, 26 columns |
| `SMS_AB_PassProperty_2020Sep.zip` | Inspections and violations: 623,004 rows, 21 columns |
| `crash_records_20200925_5y_digit7.csv` | Crash records of five years on file on the snapshot date, for the sample |
| `crashes_20190926_20200925_digit7_known20200925.csv` | Crash counts in the year before the snapshot |
| `crashes_20201001_20210930_digit7.csv` | Crash counts in the label year |

For the next-year test:

| File in `data/raw/` | Contents |
|---|---|
| `FMCSA_CENSUS1_2021Oct.zip` | All registered carriers, October 2021: 1,891,310 rows, 26 columns |
| `SMS_AB_PassProperty_2021Oct.zip` | Inspections and violations: 743,957 rows, 21 columns |
| `crash_records_20211029_5y_digit7.csv` | Crash records of five years on file on 29 October 2021 |
| `crashes_20201029_20211029_digit7_known20211029.csv` | Crash counts in the year before that date |
| `crashes_20211101_20221031_digit7.csv` | Crash counts from November 2021 to October 2022 |

The four zip files are copies of FMCSA files from the Internet Archive. They have stored checksums.
The crash files come from [data.transportation.gov](https://data.transportation.gov/d/aayw-vxb3),
downloaded in December 2026.

To make all the tables again from these files, run:

```bash
python -m hammerlane benchmark --from-source
```

## Contact details in the census files

FMCSA publishes the two census files. They contain the data that carriers gave: names, street and mail
addresses, telephone and fax numbers and email addresses. Many carriers are one person. Thus much of
this data is about individual persons.

- The code never reads these columns.
- Do not use these files to contact, sell to or make a profile of a person.
- Do not copy the names or contact details into code, tests, issues or documents.
- To ask us to remove an item, open an issue. Do not put the item in the issue.

Git ignores other snapshots that you download. The [dataset guide](../docs/datasets.md) gives the
sources, fields, known problems and terms of use.
