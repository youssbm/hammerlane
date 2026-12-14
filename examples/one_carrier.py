"""Calculate features for one invented carrier. No download is necessary.

Run this from the repository root:  python examples/one_carrier.py
"""

import datetime as dt

import pandas as pd

from hammerlane import engineering

SNAPSHOT = dt.date(2020, 9, 25)

# An invented carrier with 4 trucks. It is not a real company.
carrier = {
    "vehicle_count": 4,
    "driver_count": 6,
    "annual_miles": 320_000,
    "registration_age_years": 7.2,
    "days_since_form_update": 200,
    "inspection_count": 10,
    "driver_inspection_count": 10,
    "driver_out_of_service_inspection_count": 1,
    "vehicle_inspection_count": 8,
    "vehicle_out_of_service_inspection_count": 3,
}
# Inspections with a violation, in each safety category.
violations = {
    "unsafe_driving": 3,
    "driving_hours": 2,
    "driver_fitness": 0,
    "drugs_alcohol": 0,
    "vehicle_maintenance": 5,
}
for category, count in violations.items():
    carrier[f"{category}_violation_inspection_count"] = count
    carrier[f"{category}_severity_score"] = 0.0
    carrier[f"has_serious_{category}_violation"] = 0.0

crashes = pd.DataFrame(
    [
        # carrier, date, deaths, injuries, hazardous material released
        (7, "2020-08-10", 0, 1, 0),
        (7, "2019-05-02", 0, 0, 0),
        (7, "2017-03-15", 0, 0, 0),
    ],
    columns=["dot_number", "date", "fatalities", "injuries", "hazmat"],
)
crashes["date"] = pd.to_datetime(crashes["date"])

X = pd.DataFrame([carrier], index=[7]).astype(float)
rates = engineering.rate_features(X)
history = engineering.history_features(crashes, SNAPSHOT, X["vehicle_count"])

for title, frame in (("Ratios and flags", rates), ("Crash history", history)):
    print(f"\n{title}")
    for name, value in frame.iloc[0].items():
        print(f"  {name:50s} {value:,.2f}")
