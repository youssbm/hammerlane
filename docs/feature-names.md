# Feature name changes

All features and the label have new names. The values did not change. Release 0.3.0 and earlier use
the old names. Refer to the [feature dictionary](features.md) for the meaning of each feature.

## Rules for the new names

- Use full words.
- A name that ends in `_count` or starts with a plural noun is a number of items.
- A name that ends in `_rate` or `_percentile` is a fraction or a rate.
- A name that starts with `is_`, `has_` or `carries_` is yes (1) or no (0).
- A time period comes at the end of the name.

The columns of the federal source files keep their original names.

## Label

| Old name | New name |
|---|---|
| `crash_next_12m` | `crash_in_next_12_months` |

## Features

| Old name | New name |
|---|---|
| `power_units` | `vehicle_count` |
| `drivers` | `driver_count` |
| `mileage` | `annual_miles` |
| `years_registered` | `registration_age_years` |
| `days_since_update` | `days_since_form_update` |
| `interstate` | `is_interstate` |
| `hazmat` | `carries_hazardous_materials` |
| `passenger` | `carries_passengers` |
| `prior_crashes` | `crashes_last_12_months` |
| `insp_total` | `inspection_count` |
| `driver_insp_total` | `driver_inspection_count` |
| `driver_oos_insp_total` | `driver_out_of_service_inspection_count` |
| `vehicle_insp_total` | `vehicle_inspection_count` |
| `vehicle_oos_insp_total` | `vehicle_out_of_service_inspection_count` |
| `unsafe_driv_insp_w_viol` | `unsafe_driving_violation_inspection_count` |
| `unsafe_driv_measure` | `unsafe_driving_severity_score` |
| `unsafe_driv_ac` | `has_serious_unsafe_driving_violation` |
| `hos_driv_insp_w_viol` | `driving_hours_violation_inspection_count` |
| `hos_driv_measure` | `driving_hours_severity_score` |
| `hos_driv_ac` | `has_serious_driving_hours_violation` |
| `driv_fit_insp_w_viol` | `driver_fitness_violation_inspection_count` |
| `driv_fit_measure` | `driver_fitness_severity_score` |
| `driv_fit_ac` | `has_serious_driver_fitness_violation` |
| `contr_subst_insp_w_viol` | `drugs_alcohol_violation_inspection_count` |
| `contr_subst_measure` | `drugs_alcohol_severity_score` |
| `contr_subst_ac` | `has_serious_drugs_alcohol_violation` |
| `veh_maint_insp_w_viol` | `vehicle_maintenance_violation_inspection_count` |
| `veh_maint_measure` | `vehicle_maintenance_severity_score` |
| `veh_maint_ac` | `has_serious_vehicle_maintenance_violation` |
| `miles_per_unit` | `annual_miles_per_vehicle` |
| `mileage_missing` | `is_mileage_missing` |
| `drivers_per_unit` | `drivers_per_vehicle` |
| `inspections_per_unit` | `inspections_per_vehicle` |
| `driver_oos_rate` | `driver_out_of_service_rate` |
| `vehicle_oos_rate` | `vehicle_out_of_service_rate` |
| `unsafe_driv_rate` | `unsafe_driving_violation_rate` |
| `hos_driv_rate` | `driving_hours_violation_rate` |
| `driv_fit_rate` | `driver_fitness_violation_rate` |
| `contr_subst_rate` | `drugs_alcohol_violation_rate` |
| `veh_maint_rate` | `vehicle_maintenance_violation_rate` |
| `unsafe_driv_per_unit` | `unsafe_driving_violation_inspections_per_vehicle` |
| `basics_violated` | `violated_category_count` |
| `acute_flags` | `serious_violation_category_count` |
| `new_carrier` | `is_new_carrier` |
| `stale_census` | `is_registration_form_old` |
| `crashes_0_6m` | `crashes_0_to_6_months_ago` |
| `crashes_6_12m` | `crashes_6_to_12_months_ago` |
| `crashes_12_24m` | `crashes_12_to_24_months_ago` |
| `crashes_24_60m` | `crashes_24_to_60_months_ago` |
| `days_since_crash` | `days_since_last_crash` |
| `fatal_crashes_24m` | `fatal_crashes_last_24_months` |
| `injury_crashes_24m` | `injury_crashes_last_24_months` |
| `weighted_crashes` | `weighted_crash_score` |
| `crashes_per_unit` | `crashes_per_vehicle_last_24_months` |
| `weighted_per_unit` | `weighted_crash_score_per_vehicle` |
| `credibility_rate` | `adjusted_crash_rate_per_vehicle` |
| `expected_crashes` | `expected_crashes_per_year` |
| `rate_vs_peers` | `crash_rate_ratio_to_peers` |
| `unsafe_driv_shrunk` | `unsafe_driving_adjusted_violation_rate` |
| `hos_driv_shrunk` | `driving_hours_adjusted_violation_rate` |
| `driv_fit_shrunk` | `driver_fitness_adjusted_violation_rate` |
| `contr_subst_shrunk` | `drugs_alcohol_adjusted_violation_rate` |
| `veh_maint_shrunk` | `vehicle_maintenance_adjusted_violation_rate` |
| `unsafe_driv_percentile` | `unsafe_driving_peer_percentile` |
| `hos_driv_percentile` | `driving_hours_peer_percentile` |
| `driv_fit_percentile` | `driver_fitness_peer_percentile` |
| `contr_subst_percentile` | `drugs_alcohol_peer_percentile` |
| `veh_maint_percentile` | `vehicle_maintenance_peer_percentile` |
