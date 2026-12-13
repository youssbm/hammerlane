"""Compute features for one invented carrier. Needs no download.

Run from the repository root:  python examples/one_carrier.py
"""

import datetime as dt

import pandas as pd

from hammerlane import engineering

SNAPSHOT = dt.date(2020, 9, 25)

# An invented carrier with 4 trucks. It does not describe any real company.
carrier = {
    "power_units": 4,
    "drivers": 6,
    "mileage": 320_000,
    "years_registered": 7.2,
    "days_since_update": 200,
    "insp_total": 10,
    "driver_insp_total": 10,
    "driver_oos_insp_total": 1,
    "vehicle_insp_total": 8,
    "vehicle_oos_insp_total": 3,
}
# Inspections with a violation, in each safety category.
violations = {"unsafe_driv": 3, "hos_driv": 2, "driv_fit": 0, "contr_subst": 0, "veh_maint": 5}
for category, count in violations.items():
    carrier[f"{category}_insp_w_viol"] = count
    carrier[f"{category}_measure"] = 0.0
    carrier[f"{category}_ac"] = 0.0

crashes = pd.DataFrame(
    [
        # carrier, date, fatalities, injuries, hazardous material released
        (7, "2020-08-10", 0, 1, 0),
        (7, "2019-05-02", 0, 0, 0),
        (7, "2017-03-15", 0, 0, 0),
    ],
    columns=["dot_number", "date", "fatalities", "injuries", "hazmat"],
)
crashes["date"] = pd.to_datetime(crashes["date"])

X = pd.DataFrame([carrier], index=[7]).astype(float)
rates = engineering.rate_features(X)
history = engineering.history_features(crashes, SNAPSHOT, X["power_units"])

for title, frame in (("Ratios and flags", rates), ("Crash history", history)):
    print(f"\n{title}")
    for name, value in frame.iloc[0].items():
        print(f"  {name:22s} {value:,.2f}")
