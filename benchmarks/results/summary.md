# Results

Random split of 2020-09. Carriers: 34212. Crash rate: 13.8%. The values are means of 3 seeds.

| budget | features | model | n_features | train_rows | roc_auc | within_band_auc | pr_auc | lift_top_decile | brier | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| all_rows | all | xgboost | 68 | 29212 | 0.8074 | 0.6877 | 0.5257 | 4.18 | 0.0899 | 1.4 |
| all_rows | all | lightgbm | 68 | 29212 | 0.8069 | 0.6868 | 0.5259 | 4.19 | 0.0899 | 1.0 |
| all_rows | history | lightgbm | 39 | 29212 | 0.8068 | 0.6863 | 0.5244 | 4.20 | 0.0900 | 0.8 |
| all_rows | all | logistic | 68 | 29212 | 0.8045 | 0.6857 | 0.5220 | 4.17 | 0.0904 | 0.4 |
| all_rows | history | xgboost | 39 | 29212 | 0.8059 | 0.6839 | 0.5239 | 4.18 | 0.0901 | 1.1 |
| all_rows | rates | lightgbm | 45 | 29212 | 0.8040 | 0.6828 | 0.5198 | 4.13 | 0.0905 | 1.6 |
| all_rows | peers | lightgbm | 42 | 29212 | 0.8042 | 0.6823 | 0.5201 | 4.16 | 0.0905 | 0.9 |
| all_rows | rates | xgboost | 45 | 29212 | 0.8034 | 0.6819 | 0.5196 | 4.13 | 0.0906 | 1.7 |
| all_rows | peers | xgboost | 42 | 29212 | 0.8038 | 0.6819 | 0.5194 | 4.16 | 0.0906 | 1.2 |
| all_rows | history | logistic | 39 | 29212 | 0.8021 | 0.6805 | 0.5203 | 4.17 | 0.0905 | 0.3 |
| all_rows | base | xgboost | 29 | 29212 | 0.8025 | 0.6799 | 0.5176 | 4.16 | 0.0908 | 3.9 |
| all_rows | base | lightgbm | 29 | 29212 | 0.8021 | 0.6791 | 0.5171 | 4.17 | 0.0908 | 0.7 |
| all_rows | rates | logistic | 45 | 29212 | 0.8001 | 0.6786 | 0.5154 | 4.13 | 0.0910 | 0.4 |
| all_rows | peers | logistic | 42 | 29212 | 0.7996 | 0.6736 | 0.5160 | 4.11 | 0.0910 | 0.2 |
| all_rows | base | logistic | 29 | 29212 | 0.7974 | 0.6719 | 0.5116 | 4.11 | 0.0914 | 0.1 |
| all_rows | base | size_only | 1 | 29212 | 0.7633 | 0.5625 | 0.4138 | 3.47 | 0.0994 | 0.0 |
| same_context | all | limix | 68 | 5000 | 0.8061 | 0.6869 | 0.5231 | 4.15 | 0.0905 | 1050.5 |
| same_context | base | limix | 29 | 5000 | 0.8026 | 0.6840 | 0.5190 | 4.12 | 0.0909 | 533.8 |
| same_context | all | xgboost | 68 | 5000 | 0.7979 | 0.6723 | 0.5117 | 4.07 | 0.0914 | 0.8 |
| same_context | history | xgboost | 39 | 5000 | 0.7963 | 0.6723 | 0.5151 | 4.05 | 0.0913 | 0.8 |
| same_context | all | lightgbm | 68 | 5000 | 0.7955 | 0.6704 | 0.5065 | 4.04 | 0.0922 | 0.5 |
| same_context | all | logistic | 68 | 5000 | 0.7948 | 0.6695 | 0.5100 | 4.08 | 0.0917 | 0.1 |
| same_context | history | logistic | 39 | 5000 | 0.7950 | 0.6694 | 0.5152 | 4.17 | 0.0911 | 0.1 |
| same_context | rates | xgboost | 45 | 5000 | 0.7941 | 0.6694 | 0.5068 | 4.01 | 0.0921 | 1.1 |
| same_context | rates | lightgbm | 45 | 5000 | 0.7934 | 0.6687 | 0.5035 | 3.99 | 0.0924 | 4.0 |
| same_context | history | lightgbm | 39 | 5000 | 0.7939 | 0.6686 | 0.5098 | 4.04 | 0.0918 | 0.7 |
| same_context | peers | xgboost | 42 | 5000 | 0.7950 | 0.6673 | 0.5062 | 3.97 | 0.0920 | 0.7 |
| same_context | base | xgboost | 29 | 5000 | 0.7929 | 0.6671 | 0.5072 | 4.03 | 0.0921 | 1.0 |
| same_context | peers | lightgbm | 42 | 5000 | 0.7938 | 0.6666 | 0.5028 | 3.97 | 0.0926 | 0.5 |
| same_context | rates | logistic | 45 | 5000 | 0.7917 | 0.6645 | 0.5051 | 4.08 | 0.0922 | 0.1 |
| same_context | base | lightgbm | 29 | 5000 | 0.7909 | 0.6645 | 0.5030 | 3.99 | 0.0925 | 0.7 |
| same_context | base | logistic | 29 | 5000 | 0.7916 | 0.6633 | 0.5067 | 4.08 | 0.0919 | 0.0 |
| same_context | peers | logistic | 42 | 5000 | 0.7921 | 0.6632 | 0.5084 | 4.03 | 0.0918 | 0.1 |
| same_context | base | size_only | 1 | 5000 | 0.7633 | 0.5625 | 0.4138 | 3.47 | 0.0994 | 0.0 |
