# Model evaluation

Generated from the verified 2026-12-08 research run. Numerical claims trace to artifacts under `reports/`.

Primary regression metrics are MAE, RMSE, MSE, R², SMAPE and MASE. Precipitation also reports occurrence precision, recall and F1 after thresholding predicted amounts. The temperature evaluation excludes MAPE. Temperature (°C) and precipitation (mm) charts use separate scales. Global models start from the same target-date partition, but scores use each model’s finite predictions. Statistical location results use a separate partition. The [validation-selected table](../reports/metrics/validation_selected_test_performance.csv) records selection on validation data. The [exploratory table](../reports/metrics/exploratory_best_test_models_by_task.csv) describes observed test minima.

| target | horizon_days | model | n | mae | rmse | r2 | mase |
| --- | --- | --- | --- | --- | --- | --- | --- |
| precip_mm | 1 | validation_weighted_ensemble | 11335 | 0.214 | 1.073 | 0.025 | 0.938 |
| precip_mm | 3 | validation_weighted_ensemble | 11360 | 0.217 | 1.074 | 0.022 | 0.953 |
| precip_mm | 7 | hist_gradient_boosting | 11360 | 0.204 | 1.084 | 0.013 | 0.898 |
| temperature_celsius | 1 | hist_gradient_boosting | 11335 | 1.635 | 2.636 | 0.860 | 0.165 |
| temperature_celsius | 3 | validation_weighted_ensemble | 11360 | 1.758 | 2.758 | 0.847 | 0.176 |
| temperature_celsius | 7 | validation_weighted_ensemble | 11360 | 1.822 | 2.798 | 0.843 | 0.182 |

On 11,167 shared one-day temperature rows, the ensemble reached 2.651 °C RMSE versus 3.325 °C for persistence, a 20.3% reduction. HistGradientBoosting led at 2.635 °C. The table above retains the earlier per-model results, including the 2.636 °C one-day HistGradientBoosting score. The supplementary LSTM reached 2.490 °C RMSE versus 2.789 °C for matched persistence on a separate 3,596-sequence test population. [Evaluation boundary and sensitivity](FINAL_SCIENTIFIC_AUDIT.md#final-assessment-scope-review)
