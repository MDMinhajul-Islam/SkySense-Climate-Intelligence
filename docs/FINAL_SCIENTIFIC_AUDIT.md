# Final scientific audit

Audit completed 8 December 2026 against the checksum-pinned Kaggle version 1106 snapshot and generated release artifacts.

## Findings resolved

- CI package discovery now installs both `skysense` and `api`; CI imports them from `$RUNNER_TEMP`, outside the checkout.
- Unit-bearing benchmark charts are target-specific: temperature uses °C and precipitation uses mm, with MAE and RMSE separated.
- Confirmatory model reporting uses validation-only selection. Lowest test results remain available only as an explicitly exploratory table.
- Geographic normalization maps all retained rows to a continent. Seventeen isolated translated country/city combinations remain source-quality flags.
- The LSTM is compared with persistence on the identical 3,596-example sequence test set and includes a training/validation loss curve.
- The dashboard works from full local Parquet artifacts or tracked lightweight reviewer artifacts and raises actionable missing-artifact errors.
- Ensemble claims were recalculated against both persistence and the best individual model for each target/horizon.

## Headline audit conclusions

The one-day temperature ensemble achieves 2.656 °C RMSE versus 3.325 °C for persistence (20.1% lower), but HistGradientBoosting is slightly better at 2.636 °C. At three and seven days the ensemble improves on HistGradientBoosting by only 0.10% and 0.17%. The one-day precipitation ensemble records 1.073 mm RMSE; at seven days it trails the best individual model by 0.07%. The LSTM reaches 2.490 °C RMSE versus 2.789 °C matched persistence (10.7% lower) on its separate evaluation population.

## Residual boundaries

The data are heterogeneous API snapshots, the period is too short for climate attribution, precipitation semantics are not guaranteed daily totals, anomaly labels lack ground truth, and the system is not an operational forecast or safety service. See `KNOWN_LIMITATIONS.md` and the final report for the full boundary statement.
