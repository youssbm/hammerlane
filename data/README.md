# Data

| Folder | Contents |
|---|---|
| [`raw/`](#original-files) | The original federal files for the two published snapshots, unchanged |
| [`benchmark/`](benchmark/README.md) | The same data cut down to what the project reads |

You do not need to download anything.

## Original files

| File in `data/raw/` | What it is |
|---|---|
| `FMCSA_CENSUS1_2020Sep.zip` | Every registered carrier, September 2020: 1,725,423 rows, 26 columns |
| `SMS_AB_PassProperty_2020Sep.zip` | Inspections and violations: 623,004 rows, 21 columns |
| `crash_records_20200925_5y_digit7.csv` | Five years of crash records on file at the snapshot date, for the sample |
| `crashes_20190926_20200925_digit7_known20200925.csv` | Crash counts in the year before the snapshot |
| `crashes_20201001_20210930_digit7.csv` | Crash counts in the label year |

For the next-year test:

| File in `data/raw/` | What it is |
|---|---|
| `FMCSA_CENSUS1_2021Oct.zip` | Every registered carrier, October 2021: 1,891,310 rows, 26 columns |
| `SMS_AB_PassProperty_2021Oct.zip` | Inspections and violations: 743,957 rows, 21 columns |
| `crash_records_20211029_5y_digit7.csv` | Five years of crash records on file at 29 October 2021 |
| `crashes_20201029_20211029_digit7_known20211029.csv` | Crash counts in the year before it |
| `crashes_20211101_20221031_digit7.csv` | Crash counts from November 2021 to October 2022 |

The four zip files are copies of FMCSA files from the Internet Archive, with pinned checksums. The
crash files were fetched from [data.transportation.gov](https://data.transportation.gov/d/aayw-vxb3)
in December 2026.

To rebuild everything from these files:

```bash
python -m hammerlane benchmark --from-source
```

## Contact details in the census files

The two census files are published by FMCSA and hold, as filed by carriers, names, street and mailing
addresses, telephone and fax numbers and email addresses. Many carriers are one person, so much of
this belongs to individuals.

- The code never loads those columns.
- Do not use these files to contact, market to or profile anyone.
- Do not copy its names or contact details into code, tests, issues or documents.
- To ask for something to be removed, open an issue without repeating the detail in it.

Other snapshots you download are ignored by git. Sources, fields, known problems and terms of use
are in the [dataset guide](../docs/datasets.md).
