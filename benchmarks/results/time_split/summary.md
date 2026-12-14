# Results

Training: 2020-09. Test: 2021-10. Carriers: 34212. Crash rate: 13.8%. The values are means of 3 seeds.

| budget | features | model | n_features | train_rows | roc_auc | within_band_auc | pr_auc | lift_top_decile | brier | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| all_rows | history | xgboost | 39 | 34212 | 0.8034 | 0.6710 | 0.5332 | 4.17 | 0.0899 | 1.1 |
| all_rows | all | xgboost | 68 | 34212 | 0.8028 | 0.6689 | 0.5327 | 4.11 | 0.0899 | 1.5 |
| all_rows | all | lightgbm | 68 | 34212 | 0.8025 | 0.6680 | 0.5313 | 4.16 | 0.0900 | 1.0 |
| all_rows | all | logistic | 68 | 34212 | 0.8012 | 0.6670 | 0.5316 | 4.14 | 0.0899 | 0.4 |
| all_rows | history | lightgbm | 39 | 34212 | 0.8019 | 0.6670 | 0.5314 | 4.17 | 0.0900 | 0.6 |
| all_rows | peers | xgboost | 42 | 34212 | 0.8016 | 0.6665 | 0.5279 | 4.14 | 0.0904 | 1.3 |
| all_rows | peers | lightgbm | 42 | 34212 | 0.8005 | 0.6643 | 0.5260 | 4.14 | 0.0906 | 0.9 |
| all_rows | rates | xgboost | 45 | 34212 | 0.7994 | 0.6636 | 0.5274 | 4.15 | 0.0905 | 1.1 |
| all_rows | base | xgboost | 29 | 34212 | 0.7994 | 0.6632 | 0.5262 | 4.11 | 0.0906 | 0.9 |
| all_rows | history | logistic | 39 | 34212 | 0.7987 | 0.6622 | 0.5297 | 4.13 | 0.0901 | 0.2 |
| all_rows | base | lightgbm | 29 | 34212 | 0.7990 | 0.6622 | 0.5246 | 4.13 | 0.0907 | 0.6 |
| all_rows | rates | lightgbm | 45 | 34212 | 0.7984 | 0.6610 | 0.5253 | 4.12 | 0.0907 | 0.6 |
| all_rows | rates | logistic | 45 | 34212 | 0.7975 | 0.6602 | 0.5247 | 4.09 | 0.0906 | 0.2 |
| all_rows | peers | logistic | 42 | 34212 | 0.7987 | 0.6598 | 0.5253 | 4.06 | 0.0906 | 0.2 |
| all_rows | base | logistic | 29 | 34212 | 0.7959 | 0.6558 | 0.5225 | 4.08 | 0.0909 | 0.2 |
| all_rows | base | size_only | 1 | 34212 | 0.7667 | 0.5594 | 0.4383 | 3.67 | 0.0978 | 0.0 |
| same_context | all | limix | 68 | 5000 | 0.8023 | 0.6716 | 0.5285 | 4.08 | 0.0906 | 1157.0 |
| same_context | base | limix | 29 | 5000 | 0.8005 | 0.6690 | 0.5244 | 4.11 | 0.0910 | 511.5 |
| same_context | history | xgboost | 39 | 5000 | 0.7961 | 0.6645 | 0.5199 | 4.11 | 0.0912 | 0.7 |
| same_context | history | lightgbm | 39 | 5000 | 0.7942 | 0.6628 | 0.5122 | 4.04 | 0.0920 | 0.5 |
| same_context | all | logistic | 68 | 5000 | 0.7932 | 0.6616 | 0.5105 | 4.08 | 0.0922 | 0.1 |
| same_context | all | xgboost | 68 | 5000 | 0.7956 | 0.6611 | 0.5205 | 4.08 | 0.0911 | 0.8 |
| same_context | base | lightgbm | 29 | 5000 | 0.7922 | 0.6590 | 0.5084 | 4.04 | 0.0925 | 0.5 |
| same_context | peers | xgboost | 42 | 5000 | 0.7937 | 0.6584 | 0.5149 | 4.05 | 0.0918 | 0.7 |
| same_context | all | lightgbm | 68 | 5000 | 0.7926 | 0.6574 | 0.5152 | 4.04 | 0.0918 | 0.6 |
| same_context | history | logistic | 39 | 5000 | 0.7928 | 0.6565 | 0.5163 | 4.06 | 0.0916 | 0.1 |
| same_context | base | xgboost | 29 | 5000 | 0.7918 | 0.6565 | 0.5127 | 4.11 | 0.0920 | 0.7 |
| same_context | rates | logistic | 45 | 5000 | 0.7913 | 0.6564 | 0.5091 | 4.00 | 0.0923 | 0.1 |
| same_context | rates | xgboost | 45 | 5000 | 0.7921 | 0.6563 | 0.5148 | 4.11 | 0.0917 | 0.7 |
| same_context | peers | lightgbm | 42 | 5000 | 0.7916 | 0.6561 | 0.5116 | 4.07 | 0.0921 | 0.6 |
| same_context | peers | logistic | 42 | 5000 | 0.7918 | 0.6536 | 0.5107 | 4.01 | 0.0922 | 0.1 |
| same_context | rates | lightgbm | 45 | 5000 | 0.7897 | 0.6525 | 0.5111 | 4.07 | 0.0924 | 0.5 |
| same_context | base | logistic | 29 | 5000 | 0.7911 | 0.6511 | 0.5110 | 4.03 | 0.0922 | 0.0 |
| same_context | base | size_only | 1 | 5000 | 0.7667 | 0.5594 | 0.4383 | 3.67 | 0.0979 | 0.0 |
