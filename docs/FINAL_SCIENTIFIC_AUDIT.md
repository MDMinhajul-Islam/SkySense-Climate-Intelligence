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

## Final assessment scope review

The reported partitions are chronological by **target date**. The model features use the forecast origin, but the published validation/test split does not impose an additional gap on origins. The validation window ends on 14 August 2026. At three and seven days, respectively, 374 and 1,134 test origins per target precede that date. A further 191, 191, and 192 per target at horizons 1, 3, and 7 fall on 14 August itself. The full-period scores are therefore retrospective target-date benchmarks. Prospective claims about the first boundary forecasts would require an origin-aware split with an explicit gap before evaluation and validation.

An origin-date sensitivity check on the [same saved test predictions](../reports/metrics/test_predictions.csv) retained origins from 15 August onward. The following RMSE entries use matched rows across the three reported models. This is a post-hoc subset check using the published fits and weights.

| Target | Days | Rows | Persistence | HistGradientBoosting | Ensemble |
|---|---:|---:|---:|---:|---:|
| Temperature, °C | 1 | 10,984 | 3.3353 | 2.6445 | 2.6599 |
| Temperature, °C | 3 | 10,643 | 3.1955 | 2.2731 | 2.2650 |
| Temperature, °C | 7 | 9,897 | 3.3554 | 2.3292 | 2.3281 |
| Precipitation, mm per snapshot | 1 | 10,984 | 1.5003 | 1.0759 | 1.0724 |
| Precipitation, mm per snapshot | 3 | 10,643 | 1.4802 | 1.0889 | 1.0883 |
| Precipitation, mm per snapshot | 7 | 9,897 | 1.5197 | 1.0138 | 1.0148 |

The one-day temperature ensemble still improves on persistence and trails HistGradientBoosting. At seven days, the ordering depends on row eligibility. Across all 10,034 later origins available to both fitted predictions, HistGradientBoosting achieves 2.3350 °C and the ensemble 2.3397 °C. Restricting further to rows scored by persistence gives the ordering shown in the table.

The published per-model errors are computed on finite prediction and observation pairs. For the full one-day temperature window, the ensemble scored 11,335 rows and persistence scored 11,167. On their shared 11,167 rows, RMSE was 3.325 °C for persistence, 2.651 °C for the ensemble and 2.635 °C for HistGradientBoosting, a matched 20.3% reduction against persistence. The existing supplementary slides and recorded charts show the earlier published comparison. The final report and README use the matched comparison in their summaries.

The published tabular MASE scale uses consecutive values of the pooled training target. Because that denominator can cross locations, use MAE and RMSE for headline comparisons.
