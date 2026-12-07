# SkySense Climate Intelligence: Global Weather Forecasting, Environmental Analytics, and Explainable Machine Learning

**Developer:** Md. Minhajul Islam  
**Generated:** 2026-12-08  
**Dataset:** Global Weather Repository by Nidula Elgiriyewithana, Kaggle  

## Executive summary

This study analyzed 170,928 source observations with 41 fields across 211 country or territory labels and 490 coordinate-level locations. The snapshot covers 2024-05-16 through 2026-10-13. The cleaning pipeline produced 170,511 latest-per-location daily snapshots and removed 417 duplicate intraday records or invalid rows.

The primary evaluation uses chronological target-date partitions. Model selection and ensemble weights use validation data only. The final test window remains untouched until evaluation. The lowest RMSE in the combined benchmark was 1.073 for precip_mm at 1 day(s) using validation_weighted_ensemble. Cross-target RMSE values are not directly comparable because their units differ.

## PM Accelerator mission and attribution

The official Product Manager Accelerator site states that its mission includes breaking down financial barriers and improving educational fairness. Source: https://www.pmaccelerator.io/ (accessed 2026-12-08). This independent assessment project does not imply PM Accelerator sponsorship, ownership, or endorsement.

## Dataset and timestamp semantics

The assessment-required `last_updated` field represents the weather API record/update timestamp. A row is a snapshot at that time. The project keeps the latest record for each location and calendar date. It does not relabel snapshots as daily averages, daily extrema, or precipitation totals.

- SHA-256: `be39946635a451996421eaaacfba0d0b5727c6a599f3a57566f79ec2ac8ecb56`
- Raw observations: 170,928
- Raw fields: 41
- Literal missing values: 0
- Exact raw duplicate rows: 0

## Data cleaning and validation

The pipeline parses both timestamp representations, validates physical ranges, normalizes identifiers, replaces non-finite values, retains extreme but physically plausible weather, and maps countries to continents. It treats confirmed range violations as missing rather than automatically deleting extreme observations. There were 19 physical-range violations set to missing and 893 rows with transparent unmapped continent labels.

## Forecasting methodology

Targets are temperature in degrees Celsius and precipitation snapshots in millimeters at 1, 3, and 7 calendar-day horizons. Global models use exact calendar-aligned location lags, lagged rolling statistics, cyclic calendar terms, and coordinates. No feature uses the current target or a future observation. Baselines include persistence and a historical rolling mean. Machine-learning models include Ridge, histogram gradient boosting, and random forest. The ensemble combines compatible models using inverse validation RMSE weights. A split-conformal absolute-residual quantile produces 90% intervals.

## Measured model results

| target | horizon_days | model | n | mae | rmse | r2 | mase |
| --- | --- | --- | --- | --- | --- | --- | --- |
| precip_mm | 1 | validation_weighted_ensemble | 11335 | 0.214 | 1.073 | 0.025 | 0.938 |
| precip_mm | 3 | validation_weighted_ensemble | 11360 | 0.217 | 1.074 | 0.022 | 0.953 |
| precip_mm | 7 | hist_gradient_boosting | 11360 | 0.204 | 1.084 | 0.013 | 0.898 |
| temperature_celsius | 1 | hist_gradient_boosting | 11335 | 1.635 | 2.636 | 0.860 | 0.165 |
| temperature_celsius | 3 | validation_weighted_ensemble | 11360 | 1.758 | 2.758 | 0.847 | 0.176 |
| temperature_celsius | 7 | validation_weighted_ensemble | 11360 | 1.822 | 2.798 | 0.843 | 0.182 |

## Ensemble comparison with persistence

| target | horizon_days | rmse | persistence_rmse | relative_rmse_change_percent |
| --- | --- | --- | --- | --- |
| temperature_celsius | 1 | 2.656 | 3.325 | -20.135 |
| temperature_celsius | 3 | 2.758 | 3.558 | -22.475 |
| temperature_celsius | 7 | 2.798 | 3.677 | -23.913 |
| precip_mm | 1 | 1.073 | 1.496 | -28.296 |
| precip_mm | 3 | 1.074 | 1.477 | -27.334 |
| precip_mm | 7 | 1.085 | 1.542 | -29.639 |

Negative relative change means the ensemble reduced RMSE. Positive values are retained and discussed rather than hidden.

## Statistical and deep-learning experiments

Exponential smoothing and ARIMA are evaluated on the most complete representative location. Their metrics are not mixed into global rankings without the different population label. The LSTM uses 14-day location-safe sequences, train-only scaling, 4 epochs, 5,537 parameters, and `cpu`. Its held-out temperature RMSE was 2.490 on 3,596 sequences.

## Anomaly detection

The study combines location-and-month robust MAD rules with a multivariate Isolation Forest. The Isolation Forest contamination level is a review threshold, not a labeled accuracy estimate. It flagged 750 of 75,000 sampled observations for review.

## Explainability

Permutation importance is calculated on validation data, and SHAP importance provides a model-specific second view. The leading one-day temperature permutation feature was `temperature_celsius_rolling_14_mean`. Importance measures association with predictions and does not establish physical causation.

## Climate and environmental analysis

The roughly 29-month record supports seasonal and available-period weather analysis, not long-term climate-change attribution. Country and continent summaries represent sampled locations, not national-area averages. The largest absolute pooled Spearman weather-pollutant association was -0.411 between `humidity` and `air_quality_Ozone` (n=170,511). The report also provides within-location demeaned correlations to reduce location confounding. These observational associations do not establish causation.

## Limitations

- `last_updated` is an API snapshot timestamp and may differ from a standardized observation schedule.
- City sampling and coverage vary over time, which can affect pooled global summaries.
- Precipitation is modeled as the supplied snapshot measure, not asserted to be a daily total.
- Forecasts are retrospective research evaluations, not operational meteorological products.
- Unsupervised anomaly flags lack ground-truth labels.
- The time span is too short for climate-change attribution.

## Reproducibility

```powershell
python scripts\download_dataset.py
python -m skysense.pipeline --config configs\fast.json
python scripts\run_deep_learning.py
python scripts\run_explainability.py
python scripts\generate_notebooks.py
python scripts\generate_report.py
streamlit run dashboard\app.py
pytest --cov=skysense
```

## References

1. Elgiriyewithana, N. Global Weather Repository. Kaggle. https://www.kaggle.com/datasets/nelgiriyewithana/global-weather-repository (accessed 2026-12-08).
2. Product Manager Accelerator. Official site. https://www.pmaccelerator.io/ (accessed 2026-12-08).
3. Hyndman, R. J., and Athanasopoulos, G. Forecasting: Principles and Practice, 3rd ed. OTexts, 2021.
4. Lundberg, S. M., and Lee, S. I. A Unified Approach to Interpreting Model Predictions. NeurIPS, 2017.
5. Liu, F. T., Ting, K. M., and Zhou, Z. H. Isolation Forest. IEEE ICDM, 2008.
