# Paired differences (first minus second) with 95% bootstrap intervals

The name of a run is features_model_budget.

| first | second | roc_auc | within_band_auc |
|---|---|---|---|
| base_limix_same_context | base_lightgbm_same_context | +0.0117 (+0.0083 to +0.0153) | +0.0195 (+0.0127 to +0.0262) |
| base_limix_same_context | base_lightgbm_all_rows | +0.0005 (-0.0027 to +0.0037) | +0.0048 (-0.0017 to +0.0114) |
| base_limix_same_context | base_xgboost_same_context | +0.0097 (+0.0067 to +0.0128) | +0.0168 (+0.0108 to +0.0230) |
| base_limix_same_context | base_xgboost_all_rows | +0.0001 (-0.0030 to +0.0033) | +0.0040 (-0.0024 to +0.0104) |
| base_limix_same_context | base_logistic_same_context | +0.0109 (+0.0065 to +0.0154) | +0.0207 (+0.0125 to +0.0293) |
| base_limix_same_context | base_logistic_all_rows | +0.0052 (+0.0011 to +0.0090) | +0.0121 (+0.0047 to +0.0198) |
| all_limix_same_context | all_lightgbm_same_context | +0.0106 (+0.0071 to +0.0144) | +0.0165 (+0.0092 to +0.0236) |
| all_limix_same_context | all_lightgbm_all_rows | -0.0007 (-0.0038 to +0.0022) | +0.0001 (-0.0067 to +0.0065) |
| all_limix_same_context | all_xgboost_same_context | +0.0083 (+0.0051 to +0.0113) | +0.0146 (+0.0083 to +0.0201) |
| all_limix_same_context | all_xgboost_all_rows | -0.0013 (-0.0041 to +0.0016) | -0.0008 (-0.0079 to +0.0055) |
| all_limix_same_context | all_logistic_same_context | +0.0114 (+0.0073 to +0.0163) | +0.0174 (+0.0094 to +0.0263) |
| all_limix_same_context | all_logistic_all_rows | +0.0017 (-0.0017 to +0.0053) | +0.0012 (-0.0063 to +0.0087) |
| all_limix_same_context | base_limix_same_context | +0.0036 (+0.0010 to +0.0062) | +0.0030 (-0.0021 to +0.0081) |
| all_lightgbm_same_context | base_lightgbm_same_context | +0.0047 (+0.0012 to +0.0083) | +0.0059 (-0.0011 to +0.0124) |
| all_xgboost_same_context | base_xgboost_same_context | +0.0050 (+0.0023 to +0.0080) | +0.0052 (-0.0005 to +0.0107) |
| all_logistic_same_context | base_logistic_same_context | +0.0031 (-0.0015 to +0.0075) | +0.0062 (-0.0029 to +0.0136) |
