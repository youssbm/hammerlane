# Data

Your downloads go in `data/raw/`, which git ignores. Fill it with:

```bash
python -m hammerlane download
```

| File in `data/raw/` | What it is |
|---|---|
| `FMCSA_CENSUS1_2020Sep.zip` | Census snapshot: fleet size, drivers, mileage |
| `SMS_AB_PassProperty_2020Sep.zip` | Safety snapshot: 24 months of inspections |
| `crashes_*.csv` | Crash counts per carrier: last year, and the label year |
| `crash_records_*.csv` | Five years of crash records known at the snapshot |

**The census file holds personal contact details.** Do not copy, publish or commit anything from
`data/raw/`.

Sources, fields, known problems and terms of use are in the [dataset guide](../docs/datasets.md).
