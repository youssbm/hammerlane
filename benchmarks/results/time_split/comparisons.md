# Paired differences (first minus second) with 95% bootstrap intervals

The name of a run is features_model_budget.

| first | second | roc_auc | within_band_auc |
|---|---|---|---|
| base_limix_same_context | base_lightgbm_same_context | +0.0083 (+0.0044 to +0.0120) | +0.0100 (+0.0029 to +0.0179) |
| base_limix_same_context | base_lightgbm_all_rows | +0.0015 (-0.0016 to +0.0049) | +0.0068 (+0.0002 to +0.0135) |
| base_limix_same_context | base_xgboost_same_context | +0.0087 (+0.0049 to +0.0119) | +0.0125 (+0.0056 to +0.0190) |
| base_limix_same_context | base_xgboost_all_rows | +0.0011 (-0.0018 to +0.0046) | +0.0058 (-0.0012 to +0.0123) |
| base_limix_same_context | base_logistic_same_context | +0.0094 (+0.0056 to +0.0128) | +0.0179 (+0.0109 to +0.0245) |
| base_limix_same_context | base_logistic_all_rows | +0.0046 (+0.0009 to +0.0079) | +0.0132 (+0.0062 to +0.0209) |
| all_limix_same_context | all_lightgbm_same_context | +0.0097 (+0.0062 to +0.0133) | +0.0142 (+0.0070 to +0.0214) |
| all_limix_same_context | all_lightgbm_all_rows | -0.0002 (-0.0032 to +0.0029) | +0.0036 (-0.0038 to +0.0103) |
| all_limix_same_context | all_xgboost_same_context | +0.0067 (+0.0035 to +0.0099) | +0.0105 (+0.0040 to +0.0168) |
| all_limix_same_context | all_xgboost_all_rows | -0.0005 (-0.0037 to +0.0027) | +0.0028 (-0.0044 to +0.0096) |
| all_limix_same_context | all_logistic_same_context | +0.0091 (+0.0047 to +0.0131) | +0.0100 (+0.0016 to +0.0179) |
| all_limix_same_context | all_logistic_all_rows | +0.0011 (-0.0028 to +0.0047) | +0.0046 (-0.0032 to +0.0128) |
| all_limix_same_context | base_limix_same_context | +0.0018 (-0.0009 to +0.0045) | +0.0026 (-0.0022 to +0.0082) |
| all_lightgbm_same_context | base_lightgbm_same_context | +0.0004 (-0.0031 to +0.0038) | -0.0015 (-0.0083 to +0.0052) |
| all_xgboost_same_context | base_xgboost_same_context | +0.0038 (+0.0005 to +0.0067) | +0.0047 (-0.0011 to +0.0102) |
| all_logistic_same_context | base_logistic_same_context | +0.0021 (-0.0020 to +0.0063) | +0.0106 (+0.0024 to +0.0188) |
