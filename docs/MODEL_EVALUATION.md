# Model evaluation

Generated from the verified 2026-12-08 research run. Numerical claims trace to artifacts under `reports/`.

Primary regression metrics are MAE, RMSE, MSE, R2, SMAPE and MASE. Precipitation also reports occurrence precision, recall and F1 after thresholding predicted amounts. Temperature MAPE is intentionally omitted. Global models share target populations per task. Statistical location results retain a separate partition label.

| target | horizon_days | model | n | mae | rmse | r2 | mase |
| --- | --- | --- | --- | --- | --- | --- | --- |
| precip_mm | 1 | validation_weighted_ensemble | 11335 | 0.214 | 1.073 | 0.025 | 0.938 |
| precip_mm | 3 | validation_weighted_ensemble | 11360 | 0.217 | 1.074 | 0.022 | 0.953 |
| precip_mm | 7 | hist_gradient_boosting | 11360 | 0.204 | 1.084 | 0.013 | 0.898 |
| temperature_celsius | 1 | hist_gradient_boosting | 11335 | 1.635 | 2.636 | 0.860 | 0.165 |
| temperature_celsius | 3 | validation_weighted_ensemble | 11360 | 1.758 | 2.758 | 0.847 | 0.176 |
| temperature_celsius | 7 | validation_weighted_ensemble | 11360 | 1.822 | 2.798 | 0.843 | 0.182 |
