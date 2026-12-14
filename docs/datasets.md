# Dataset guide

The data comes from three public sources of the US Federal Motor Carrier Safety Administration
(FMCSA). The USDOT number connects them.

| Source | Size in this project | Supplier of the copy | Use |
|---|---|---|---|
| [Census snapshot](#census-snapshot) | 1,725,423 carriers, 78 MB as a zip file | Internet Archive copy of an FMCSA file | Features |
| [Safety snapshot](#safety-snapshot) | 623,004 carriers, 4.5 MB as a zip file | Internet Archive copy of an FMCSA file | Features, and the selection of carriers |
| [Crash File](#crash-file) | a few MB for the 10% sample | [data.transportation.gov](https://data.transportation.gov/d/aayw-vxb3) | Features and the label |

[`data/benchmark/`](../data/benchmark/README.md) has the rows and columns that the project uses. It
has made-up carrier ids and no contact details. The original files are in
[`data/raw/`](../data/README.md). `python -m hammerlane download` checks them and downloads the files
that are not there.

## Census snapshot

The file is `FMCSA_CENSUS1_2020Sep.zip`, from the data run of 25 September 2020. It has one row for
each registered carrier.

| Field | Meaning | Feature |
|---|---|---|
| `DOT_NUMBER` | USDOT number | connects the sources, never a feature |
| `NBR_POWER_UNIT` | Trucks and buses | `vehicle_count` |
| `DRIVER_TOTAL` | Drivers | `driver_count` |
| `MCS150_MILEAGE` | Miles in one year, from the registration form | `annual_miles` |
| `MCS150_DATE` | Date of the last registration form | `days_since_form_update` |
| `ADD_DATE` | Date of entry into the register | `registration_age_years` |
| `CARRIER_OPERATION` | A interstate, B intrastate hazmat, C intrastate non-hazmat | `is_interstate` |
| `HM_FLAG` | Hazardous material | `carries_hazardous_materials` |
| `PC_FLAG` | Passenger carrier | `carries_passengers` |

The file also has **names, street addresses, telephone numbers and email addresses**. Many carriers
are one person. Thus this is personal data. The loader reads only the nine columns above. Do not copy
or publish the contact details.

Know these facts:

- **The carrier gives the data.** Fleet size, drivers and mileage come from the form of the carrier.
- **The mileage is frequently empty:** in 36% of the full register, and in 5% of the carriers in this
  project.
- **The years have two digits.** A date looks like `04-MAR-98`. If a registration date is after the
  snapshot, the code reads it as a date in the 1900s.

## Safety snapshot

The file is `SMS_AB_PassProperty_2020Sep.zip`. It is the input to the FMCSA Safety Measurement System
(SMS). It has one row for each carrier, with a summary of 24 months of roadside inspections. It
includes interstate carriers, and intrastate carriers of hazardous material.

| Field | Meaning |
|---|---|
| `INSP_TOTAL` | All inspections |
| `DRIVER_INSP_TOTAL`, `VEHICLE_INSP_TOTAL` | Inspections that examined the driver, or the vehicle |
| `DRIVER_OOS_INSP_TOTAL`, `VEHICLE_OOS_INSP_TOTAL` | Inspections that put a driver or a vehicle out of service |
| `<category>_INSP_W_VIOL` | Inspections with one or more violations in the category |
| `<category>_MEASURE` | The FMCSA weighted score; higher is worse |
| `<category>_AC` | `Y` if an investigation found a serious violation in the last 12 months |

FMCSA calls a serious violation "acute or critical". The five categories are:

| Prefix in the file | Category in feature names | Includes |
|---|---|---|
| `UNSAFE_DRIV` | `unsafe_driving` | High speed, dangerous driving, telephone use, seat belts |
| `HOS_DRIV` | `driving_hours` | Hours of service: too many hours, logbook errors |
| `DRIV_FIT` | `driver_fitness` | License and medical certificate problems |
| `CONTR_SUBST` | `drugs_alcohol` | Drugs and alcohol |
| `VEH_MAINT` | `vehicle_maintenance` | Brakes, lights, tires, load restraint |

Know these facts:

- **The ReadMe in the zip file has two incorrect names.** It shows `HOS_COMPLIANCE_AC` and
  `CONTR_SUBST_SV`. The columns are `HOS_DRIV_AC` and `CONTR_SUBST_AC`.
- **This file selects the carriers.** A carrier must have one or more inspections. Approximately 31%
  of the carriers that crashed in the label year had none. This project does not include them.
- **Inspections are not random.** Carriers that drive more, or look more dangerous, get more
  inspections.

## Crash File

It has one row for each vehicle in each reportable crash. The states update it. The code reads it
through the public API.

| Field | Use |
|---|---|
| `dot_number` | Connects the sources (stored as text) |
| `report_number` | Counts a crash one time, if more than one vehicle of the carrier is in it |
| `report_date` | Puts the crash in the history window or the label window |
| `federal_recordable` | The code counts only `Y` |
| `fatalities`, `injuries`, `hazmat_released` | Severity, for history features |
| `add_date` | Date of entry into the system, for the point-in-time filter |

Know these facts:

- **Records arrive late.** The sample has 8,713 crashes dated 1 January to 25 September 2020. Of
  these, 1,103 arrived after 25 September.
- **The features use only the records on file on the snapshot date.** The label uses all the records
  available on the day of the download.
- **The file changes.** A later download can be slightly different. To download it again, delete
  `data/raw/crash*.csv`.
- **No fault.** The data counts a recordable crash if the driver of the carrier did not cause it.

## The feature table

| | |
|---|---|
| Rows | 34,212 carriers with a USDOT number that ends in 7 |
| Columns | 68 features ([dictionary](features.md)) |
| Label | `crash_in_next_12_months`: a recordable crash from 1 October 2020 to 30 September 2021 |
| Crash rate | 13.8% |

## Other snapshots

The next-year test uses **October 2021** (data run of 29 October 2021). The sample has 36,854
carriers. 13.9% of them crashed between November 2021 and October 2022.

Its files have the same columns as the 2020 files. More of its carriers are new in the register (14%
against 8%). Slightly more have no mileage on file (8% against 5%).

The code lists 21 months from 2016 to 2025 for which the archive has both files. We downloaded and
checked only September 2020 and October 2021. Only these have stored checksums. Before you use a
different month, compare its columns and row counts.

## Terms of use

The federal data portal gives no license for these datasets. The snapshot files come from a web
archive of a third party. This repository includes them in `data/raw/`, with a smaller copy in
`data/benchmark/`, so that you can repeat the results.

Check the terms before you use the data again. The Apache-2.0 license is for the code, not the data.
If you have a concern about the included data, open an issue.
