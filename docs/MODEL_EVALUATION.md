# Model evaluation

Generated from the verified 2026-12-08 research run. Numerical claims trace to artifacts under `reports/`.

Primary regression metrics are MAE, RMSE, MSE, R2, SMAPE and MASE. Precipitation also reports occurrence precision, recall and F1 after thresholding predicted amounts. Temperature MAPE is intentionally omitted. Charts separate temperature (°C) from precipitation (mm); no unit-bearing axis mixes targets. Global models share target populations per task. Statistical location results retain a separate partition label. `validation_selected_test_performance.csv` is the confirmatory selection table; `exploratory_best_test_models_by_task.csv` is descriptive only.

| target | horizon_days | model | n | mae | rmse | r2 | mase |
| --- | --- | --- | --- | --- | --- | --- | --- |
| precip_mm | 1 | validation_weighted_ensemble | 11335 | 0.214 | 1.073 | 0.025 | 0.938 |
| precip_mm | 3 | validation_weighted_ensemble | 11360 | 0.217 | 1.074 | 0.022 | 0.953 |
| precip_mm | 7 | hist_gradient_boosting | 11360 | 0.204 | 1.084 | 0.013 | 0.898 |
| temperature_celsius | 1 | hist_gradient_boosting | 11335 | 1.635 | 2.636 | 0.860 | 0.165 |
| temperature_celsius | 3 | validation_weighted_ensemble | 11360 | 1.758 | 2.758 | 0.847 | 0.176 |
| temperature_celsius | 7 | validation_weighted_ensemble | 11360 | 1.822 | 2.798 | 0.843 | 0.182 |

At one day, the temperature ensemble reduces RMSE 20.1% versus persistence but trails HistGradientBoosting by 0.76%. At three and seven days its gains over HistGradientBoosting are 0.10% and 0.17%. The LSTM records 2.490 °C RMSE versus matched persistence at 2.789 °C on 3,596 sequence examples (10.7% lower); this population is not the global tabular test.
