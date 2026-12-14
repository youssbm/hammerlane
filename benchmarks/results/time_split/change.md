# Same year against next year

All 68 features (fleet size only: one). Same year is a random split of September 2020. Next
year trains on September 2020 and tests on October 2021. Change is next minus same, with a
95% bootstrap interval over test carriers. An interval that includes zero means the change
cannot be told apart from chance. LimiX-2 and the 5,000-row models learn from 5,000 rows;
"all" means every other carrier (29,212) in the same year test and all 34,212 in the next.

## AUC

| Model | Training rows | Same year | Next year | Change |
|---|---|---:|---:|---|
| LimiX-2 | 5,000 | 0.8061 | 0.8023 | -0.0039 (-0.0198 to +0.0110) |
| XGBoost | 5,000 | 0.7979 | 0.7956 | -0.0023 (-0.0184 to +0.0132) |
| LightGBM | 5,000 | 0.7955 | 0.7926 | -0.0030 (-0.0191 to +0.0129) |
| Logistic regression | 5,000 | 0.7948 | 0.7932 | -0.0016 (-0.0183 to +0.0141) |
| XGBoost | all | 0.8074 | 0.8028 | -0.0046 (-0.0208 to +0.0104) |
| LightGBM | all | 0.8069 | 0.8025 | -0.0044 (-0.0200 to +0.0102) |
| Logistic regression | all | 0.8045 | 0.8012 | -0.0033 (-0.0199 to +0.0115) |
| Fleet size only | 5,000 | 0.7633 | 0.7667 | +0.0035 (-0.0145 to +0.0196) |

## AUC within fleet size

| Model | Training rows | Same year | Next year | Change |
|---|---|---:|---:|---|
| LimiX-2 | 5,000 | 0.6869 | 0.6716 | -0.0153 (-0.0359 to +0.0062) |
| XGBoost | 5,000 | 0.6723 | 0.6611 | -0.0112 (-0.0325 to +0.0113) |
| LightGBM | 5,000 | 0.6704 | 0.6574 | -0.0130 (-0.0350 to +0.0100) |
| Logistic regression | 5,000 | 0.6695 | 0.6616 | -0.0079 (-0.0302 to +0.0144) |
| XGBoost | all | 0.6877 | 0.6689 | -0.0189 (-0.0395 to +0.0026) |
| LightGBM | all | 0.6868 | 0.6680 | -0.0188 (-0.0400 to +0.0030) |
| Logistic regression | all | 0.6857 | 0.6670 | -0.0187 (-0.0392 to +0.0018) |
| Fleet size only | 5,000 | 0.5625 | 0.5594 | -0.0031 (-0.0210 to +0.0146) |
