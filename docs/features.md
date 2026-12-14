# Feature dictionary

This page lists the 68 features that a model can use. The script `scripts/make_feature_docs.py` makes this page. Change the declarations in the code, not this file.

| Set | Contents | Features |
|---|---|---:|
| `base` | the three `base` sections below | 29 |
| `rates` | `base` + rates | 45 |
| `history` | `base` + history | 39 |
| `peers` | `base` + peers | 42 |
| `all` | all features | 68 |

## Terms

- **Vehicle:** a truck, a tractor or a bus. FMCSA calls it a power unit.
- **Out of service:** an inspector stops the driver or the vehicle.
- **Safety category:** one of five groups of rules. FMCSA calls them BASICs (Behavior Analysis and Safety Improvement Categories).
- **Peers:** carriers with a similar fleet size.

## `base`: the carrier (8)

These come from the federal registration file.

| Feature | Meaning | Calculation |
|---|---|---|
| `vehicle_count` | The trucks and buses in the fleet. | census `NBR_POWER_UNIT` |
| `driver_count` | The drivers that the carrier reports. | census `DRIVER_TOTAL` |
| `annual_miles` | Miles in one year, from the last registration form. It can be old or empty. | census `MCS150_MILEAGE` |
| `registration_age_years` | Years in the federal register. | snapshot date - `ADD_DATE` |
| `days_since_form_update` | Days since the carrier sent its last registration form. | snapshot date - `MCS150_DATE` |
| `is_interstate` | Operates across state lines. | 1 if `CARRIER_OPERATION` is A |
| `carries_hazardous_materials` | Carries a quantity of hazardous material that makes a warning sign mandatory. | 1 if `HM_FLAG` is Y |
| `carries_passengers` | Carries passengers. | 1 if `PC_FLAG` is Y |

## `base`: crashes in the last year (1)

These come from the FMCSA Crash File.

| Feature | Meaning | Calculation |
|---|---|---|
| `crashes_last_12_months` | The number of crashes in the last year. | recordable crashes in the 365 days before the snapshot, as on file on that date |

## `base`: roadside inspection record (20)

These come from the FMCSA safety file. It includes the 24 months before the snapshot.

| Feature | Meaning | Calculation |
|---|---|---|
| `inspection_count` | Roadside inspections in the last 24 months. | safety file `INSP_TOTAL` |
| `driver_inspection_count` | Inspections that examined the driver. | safety file `DRIVER_INSP_TOTAL` |
| `driver_out_of_service_inspection_count` | Driver inspections that put the driver out of service. | safety file `DRIVER_OOS_INSP_TOTAL` |
| `vehicle_inspection_count` | Inspections that examined the vehicle. | safety file `VEHICLE_INSP_TOTAL` |
| `vehicle_out_of_service_inspection_count` | Vehicle inspections that put the vehicle out of service. | safety file `VEHICLE_OOS_INSP_TOTAL` |
| `unsafe_driving_violation_inspection_count` | Inspections with a violation of unsafe driving rules, such as high speed or telephone use. | safety file `UNSAFE_DRIV_INSP_W_VIOL` |
| `unsafe_driving_severity_score` | The FMCSA score for unsafe driving, with weights for severity and age. Higher is worse. | safety file `UNSAFE_DRIV_MEASURE` |
| `has_serious_unsafe_driving_violation` | 1 if an investigation in the last 12 months found a serious violation of unsafe driving rules. | safety file `UNSAFE_DRIV_AC` |
| `driving_hours_violation_inspection_count` | Inspections with a violation of hours of service rules, such as too many hours or incorrect logbooks. | safety file `HOS_DRIV_INSP_W_VIOL` |
| `driving_hours_severity_score` | The FMCSA score for hours of service, with weights for severity and age. Higher is worse. | safety file `HOS_DRIV_MEASURE` |
| `has_serious_driving_hours_violation` | 1 if an investigation in the last 12 months found a serious violation of hours of service rules. | safety file `HOS_DRIV_AC` |
| `driver_fitness_violation_inspection_count` | Inspections with a violation of driver fitness rules, such as license or medical certificate problems. | safety file `DRIV_FIT_INSP_W_VIOL` |
| `driver_fitness_severity_score` | The FMCSA score for driver fitness, with weights for severity and age. Higher is worse. | safety file `DRIV_FIT_MEASURE` |
| `has_serious_driver_fitness_violation` | 1 if an investigation in the last 12 months found a serious violation of driver fitness rules. | safety file `DRIV_FIT_AC` |
| `drugs_alcohol_violation_inspection_count` | Inspections with a violation of drugs or alcohol rules, such as possession or use. | safety file `CONTR_SUBST_INSP_W_VIOL` |
| `drugs_alcohol_severity_score` | The FMCSA score for drugs or alcohol, with weights for severity and age. Higher is worse. | safety file `CONTR_SUBST_MEASURE` |
| `has_serious_drugs_alcohol_violation` | 1 if an investigation in the last 12 months found a serious violation of drugs or alcohol rules. | safety file `CONTR_SUBST_AC` |
| `vehicle_maintenance_violation_inspection_count` | Inspections with a violation of vehicle maintenance rules, such as brakes, lights, tires or load. | safety file `VEH_MAINT_INSP_W_VIOL` |
| `vehicle_maintenance_severity_score` | The FMCSA score for vehicle maintenance, with weights for severity and age. Higher is worse. | safety file `VEH_MAINT_MEASURE` |
| `has_serious_vehicle_maintenance_violation` | 1 if an investigation in the last 12 months found a serious violation of vehicle maintenance rules. | safety file `VEH_MAINT_AC` |

## `rates`: the same data compared with the carrier size (16)

These are ratios and flags. There is no fit step.

| Feature | Meaning | Calculation |
|---|---|---|
| `annual_miles_per_vehicle` | The miles that each vehicle moves in one year. | annual_miles / vehicle_count. Empty if there is no value or it is more than 500,000 |
| `is_mileage_missing` | The carrier did not give its mileage. | 1 if there is no mileage value |
| `drivers_per_vehicle` | A high value shows that drivers share vehicles. | driver_count / vehicle_count |
| `inspections_per_vehicle` | Inspections for each vehicle. A vehicle that is on the road more gets more inspections. | inspection_count / vehicle_count |
| `driver_out_of_service_rate` | The fraction of driver inspections that put the driver out of service. | driver_out_of_service_inspection_count / driver_inspection_count |
| `vehicle_out_of_service_rate` | The fraction of vehicle inspections that put the vehicle out of service. | vehicle_out_of_service_inspection_count / vehicle_inspection_count |
| `unsafe_driving_violation_rate` | The fraction of inspections that found a violation of unsafe driving rules. | unsafe_driving_violation_inspection_count / inspection_count |
| `driving_hours_violation_rate` | The fraction of inspections that found a violation of hours of service rules. | driving_hours_violation_inspection_count / driver_inspection_count |
| `driver_fitness_violation_rate` | The fraction of inspections that found a violation of driver fitness rules. | driver_fitness_violation_inspection_count / driver_inspection_count |
| `drugs_alcohol_violation_rate` | The fraction of inspections that found a violation of drugs or alcohol rules. | drugs_alcohol_violation_inspection_count / driver_inspection_count |
| `vehicle_maintenance_violation_rate` | The fraction of inspections that found a violation of vehicle maintenance rules. | vehicle_maintenance_violation_inspection_count / vehicle_inspection_count |
| `unsafe_driving_violation_inspections_per_vehicle` | Inspections with an unsafe driving violation, for each vehicle. | unsafe_driving_violation_inspection_count / vehicle_count |
| `violated_category_count` | A high value shows that the problems are in many areas. | number of the 5 safety categories with a violation |
| `serious_violation_category_count` | Categories where an investigation in the last 12 months found a serious violation. | sum of the 5 has_serious_..._violation features |
| `is_new_carrier` | The carrier is new and has a short record. | 1 if registration_age_years < 1.5 |
| `is_registration_form_old` | The registration form is more than two years old. Its data can be incorrect. | 1 if days_since_form_update > 730 or empty |

## `history`: a longer crash record with weights (10)

These use only the crash records that were on file on the snapshot date.

| Feature | Meaning | Calculation |
|---|---|---|
| `crashes_0_to_6_months_ago` | Very recent crashes. | recordable crashes 0 to 6 months before the snapshot |
| `crashes_6_to_12_months_ago` | Other crashes in the last year. | recordable crashes 6 to 12 months before the snapshot |
| `crashes_12_to_24_months_ago` | Crashes in the year before the last year. | recordable crashes 12 to 24 months before the snapshot |
| `crashes_24_to_60_months_ago` | Older crashes. They show if the problem continues for a long time. | recordable crashes 24 to 60 months before the snapshot |
| `days_since_last_crash` | The time without a crash. | days since the last crash, with a maximum of 5 years |
| `fatal_crashes_last_24_months` | Crashes that caused a death. | crashes with a death, 24 months |
| `injury_crashes_last_24_months` | Crashes that caused an injury. | crashes with an injury, 24 months |
| `weighted_crash_score` | One score. Recent crashes and severe crashes have more weight. | sum of (time weight x severity), 24 months. Time weight: 3 (0 to 6 months), 2 (6 to 12), 1 (12 to 24). Severity: 1 for a tow-away, 2 for an injury or a death, plus 1 if hazardous material was released |
| `crashes_per_vehicle_last_24_months` | Crashes compared with the fleet size. | crashes in 24 months / vehicle_count |
| `weighted_crash_score_per_vehicle` | The weighted score compared with the fleet size. | weighted_crash_score / vehicle_count |

## `peers`: values compared with similar fleets (13)

The fit step uses training rows only and no labels. The fleet size groups are 0 to 1, 2 to 5, 6 to 20, 21 to 100 and more than 100 vehicles.

| Feature | Meaning | Calculation |
|---|---|---|
| `adjusted_crash_rate_per_vehicle` | Crashes for each vehicle in one year. With little data, the value moves toward the peer rate. | (crashes in 24 months + k x peer rate) / (vehicle years + k), vehicle years = 2 x vehicle_count |
| `expected_crashes_per_year` | The crashes in one year that the record predicts. | adjusted_crash_rate_per_vehicle x vehicle_count |
| `crash_rate_ratio_to_peers` | A value of more than 1 is worse than fleets of a similar size. | adjusted_crash_rate_per_vehicle / peer rate |
| `unsafe_driving_adjusted_violation_rate` | unsafe_driving_violation_rate, made more stable for carriers with few inspections. | (unsafe_driving_violation_inspection_count + 10 x peer rate) / (inspection_count + 10) |
| `driving_hours_adjusted_violation_rate` | driving_hours_violation_rate, made more stable for carriers with few inspections. | (driving_hours_violation_inspection_count + 10 x peer rate) / (driver_inspection_count + 10) |
| `driver_fitness_adjusted_violation_rate` | driver_fitness_violation_rate, made more stable for carriers with few inspections. | (driver_fitness_violation_inspection_count + 10 x peer rate) / (driver_inspection_count + 10) |
| `drugs_alcohol_adjusted_violation_rate` | drugs_alcohol_violation_rate, made more stable for carriers with few inspections. | (drugs_alcohol_violation_inspection_count + 10 x peer rate) / (driver_inspection_count + 10) |
| `vehicle_maintenance_adjusted_violation_rate` | vehicle_maintenance_violation_rate, made more stable for carriers with few inspections. | (vehicle_maintenance_violation_inspection_count + 10 x peer rate) / (vehicle_inspection_count + 10) |
| `unsafe_driving_peer_percentile` | The position among similar fleets for unsafe driving. Higher is worse. Many carriers have zero, so a carrier with no violation can get a high value. | fraction of similar fleets with unsafe_driving_severity_score less than or equal to this value |
| `driving_hours_peer_percentile` | The position among similar fleets for hours of service. Higher is worse. Many carriers have zero, so a carrier with no violation can get a high value. | fraction of similar fleets with driving_hours_severity_score less than or equal to this value |
| `driver_fitness_peer_percentile` | The position among similar fleets for driver fitness. Higher is worse. Many carriers have zero, so a carrier with no violation can get a high value. | fraction of similar fleets with driver_fitness_severity_score less than or equal to this value |
| `drugs_alcohol_peer_percentile` | The position among similar fleets for drugs or alcohol. Higher is worse. Many carriers have zero, so a carrier with no violation can get a high value. | fraction of similar fleets with drugs_alcohol_severity_score less than or equal to this value |
| `vehicle_maintenance_peer_percentile` | The position among similar fleets for vehicle maintenance. Higher is worse. Many carriers have zero, so a carrier with no violation can get a high value. | fraction of similar fleets with vehicle_maintenance_severity_score less than or equal to this value |

## Sources of the ideas

- [GAO-14-114](https://www.gao.gov/products/gao-14-114): a study of crash prediction from carrier records, by the US Government Accountability Office. In its models, violation rates increased ROC AUC from approximately 0.75 to 0.77.
- [FMCSA Safety Measurement System method](https://csa.fmcsa.dot.gov/Documents/SMSMethodology.pdf): the safety categories, and weights for the age and severity of crashes.
- Bühlmann and Gisler, *A Course in Credibility Theory and its Applications* (Springer, 2005): how to move a value with little data toward a peer rate.

This project made the formulas. They are not official FMCSA scores.
