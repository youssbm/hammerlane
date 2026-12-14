# Dataset guide

Three public sources from the US Federal Motor Carrier Safety Administration (FMCSA), joined on the
USDOT number.

| Source | Size used here | Provider of the copy | Used for |
|---|---|---|---|
| [Census snapshot](#census-snapshot) | 1,725,423 carriers, 78 MB zipped | Internet Archive copy of an FMCSA file | Features |
| [Safety snapshot](#safety-snapshot) | 623,004 carriers, 4.5 MB zipped | Internet Archive copy of an FMCSA file | Features, and who is included |
| [Crash File](#crash-file) | a few MB for the 10% sample | [data.transportation.gov](https://data.transportation.gov/d/aayw-vxb3) | Features and the label |

The rows and columns the project uses are included in
[`data/benchmark/`](../data/benchmark/README.md), with made-up carrier ids and no contact details.
The original files are in [`data/raw/`](../data/README.md). `python -m hammerlane download` checks
them and fetches any that are missing.

## Census snapshot

File `FMCSA_CENSUS1_2020Sep.zip`, from the data run of 25 September 2020. One row per registered
carrier.

| Field | Meaning | Becomes |
|---|---|---|
| `DOT_NUMBER` | USDOT number | the join key, never a feature |
| `NBR_POWER_UNIT` | Trucks and buses | `power_units` |
| `DRIVER_TOTAL` | Drivers | `drivers` |
| `MCS150_MILEAGE` | Annual miles on the registration form | `mileage` |
| `MCS150_DATE` | Date the form was last filed | `days_since_update` |
| `ADD_DATE` | Date the carrier entered the register | `years_registered` |
| `CARRIER_OPERATION` | A interstate, B intrastate hazmat, C intrastate non-hazmat | `interstate` |
| `HM_FLAG` | Hazardous material | `hazmat` |
| `PC_FLAG` | Passenger carrier | `passenger` |

The file also holds **names, street addresses, telephone numbers and email addresses**. Many carriers
are one person, so this is personal data. The loader asks for the nine columns above and nothing
else. Do not copy, publish or commit the raw file.

Things to know:

- **Self-reported.** Fleet size, drivers and mileage come from the carrier's own form.
- **Mileage is often blank:** in 36% of the whole register, and 5% of the carriers modelled here.
- **Two-digit years.** Dates look like `04-MAR-98`. A registration date after the snapshot is read as
  the 1900s.

## Safety snapshot

File `SMS_AB_PassProperty_2020Sep.zip`, the input to FMCSA's Safety Measurement System (SMS). One row
per carrier, summarising 24 months of roadside inspections. It covers interstate carriers and
intrastate carriers of hazardous material.

| Field | Meaning |
|---|---|
| `INSP_TOTAL` | All inspections |
| `DRIVER_INSP_TOTAL`, `VEHICLE_INSP_TOTAL` | Inspections that examined the driver, or the vehicle |
| `DRIVER_OOS_INSP_TOTAL`, `VEHICLE_OOS_INSP_TOTAL` | Inspections that took one out of service |
| `<category>_INSP_W_VIOL` | Inspections with at least one violation in the category |
| `<category>_MEASURE` | FMCSA's weighted performance measure; higher is worse |
| `<category>_AC` | `Y` if an investigation found an acute or critical breach in the last 12 months |

The five categories:

| Prefix | Covers |
|---|---|
| `UNSAFE_DRIV` | Speeding, reckless driving, phone use, seat belts |
| `HOS_DRIV` | Hours of service: driving too long, logbook errors |
| `DRIV_FIT` | Licence and medical certificate problems |
| `CONTR_SUBST` | Drugs and alcohol |
| `VEH_MAINT` | Brakes, lights, tyres, load securement |

Things to know:

- **The ReadMe inside the zip disagrees with the file** on two names. It lists `HOS_COMPLIANCE_AC` and
  `CONTR_SUBST_SV`; the columns are actually `HOS_DRIV_AC` and `CONTR_SUBST_AC`.
- **It decides who is modelled.** A carrier needs at least one inspection to be included. About 31% of
  the carriers that crashed in the label year had none, so they are outside this project.
- **Inspections are not random.** Carriers that drive more, or look riskier, are stopped more.

## Crash File

One row per vehicle per reportable crash, updated by states. Read through the public API.

| Field | Use |
|---|---|
| `dot_number` | Join key (stored as text) |
| `report_number` | Counts a crash once, even with several of the carrier's vehicles |
| `report_date` | Places the crash in the history or label window |
| `federal_recordable` | Only `Y` is counted |
| `fatalities`, `injuries`, `hazmat_released` | Severity, for history features |
| `add_date` | When the record entered the system: the point-in-time filter |

Things to know:

- **Records arrive late.** Of 8,713 crashes dated 1 January to 25 September 2020 in the sample, 1,103
  were entered after 25 September. Features use only records entered by the snapshot date. The label
  uses every record available when you download.
- **The file is revised.** A later download can differ slightly. Delete `data/raw/crash*.csv` to
  fetch again.
- **No fault.** A recordable crash counts whether or not the carrier's driver caused it.

## The modelling table

| | |
|---|---|
| Rows | 34,212 carriers with a USDOT number ending in 7 |
| Columns | 68 features ([dictionary](features.md)) |
| Label | `crash_next_12m`: any recordable crash from 1 October 2020 to 30 September 2021 |
| Positive share | 13.8% |

## Other snapshots

The next-year test uses **October 2021** (data run of 29 October 2021): 36,854 carriers in the sample,
of which 13.9% crashed between November 2021 and October 2022. Its files have the same columns as
the 2020 ones. More of its carriers are newly registered (14% against 8%) and slightly more have no
mileage on file (8% against 5%).

The code lists 21 months for which the archive holds both files, from 2016 to 2025. Only September
2020 and October 2021 have been downloaded, checked and checksum-pinned. Treat any other month as unverified: compare
its columns and row counts before trusting a result.

## Terms of use

The federal data portal states no licence for these datasets, and the snapshot files come from a
third-party web archive. This repository includes them in `data/raw/`, and a reduced copy in
`data/benchmark/`, so results can be reproduced. Check the terms yourself before reusing it. The Apache-2.0 licence covers the code,
not the data. If you have a concern about the included data, please open an issue.
