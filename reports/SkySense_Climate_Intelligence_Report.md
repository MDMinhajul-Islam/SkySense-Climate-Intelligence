# SkySense Climate Intelligence

**Final scientific audit release**

**Developer:** Md. Minhajul Islam  
**Assessment:** PM Accelerator Advanced Data Science Technical Assessment

**Release date:** 8 December 2026

## Executive summary

This study analyzes 170,928 weather API records across 490 coordinate-level locations. It produces 170,511 latest-per-location daily snapshots and evaluates temperature and precipitation snapshot forecasts at 1, 3, and 7 calendar-day horizons. On 11,167 shared one-day temperature test rows, RMSE was 3.325 °C for persistence, 2.651 °C for the ensemble, and 2.635 °C for HistGradientBoosting. The ensemble reduced RMSE by 20.3% versus persistence.

## Research objectives

The project tests leakage-safe global forecasting, examines anomalies and seasonal patterns, analyzes environmental associations, maps sampled locations, and compares complementary explainability methods. It treats every row as an API snapshot rather than a standardized daily meteorological observation.

## PM Accelerator mission

The official Product Manager Accelerator site describes a mission to break down financial barriers and improve educational fairness. Source: https://www.pmaccelerator.io/ (accessed 8 December 2026). This independent assessment does not imply sponsorship, ownership, or endorsement.

## Dataset provenance and version

- Kaggle dataset: `nelgiriyewithana/global-weather-repository`
- Kaggle version: 1106, published 2026-10-13T05:48:05.777Z
- File: `GlobalWeatherRepository.csv`, 45,066,643 bytes
- SHA-256: `be39946635a451996421eaaacfba0d0b5727c6a599f3a57566f79ec2ac8ecb56`
- Coverage: 2024-05-16 through 2026-10-13
- Timestamp meaning: `last_updated` is the API update timestamp, not a daily mean, extreme, or accumulation boundary.

## Cleaning and normalization

The pipeline consolidates 417 repeated intraday snapshots, sets 19 range violations to missing, preserves plausible extremes, and performs no target imputation for evaluation. Reviewed translated country labels reduce unmapped continent rows from 893 to 0. Seventeen one-row translated labels have implausible city-country combinations in the source; the pipeline maps their country label but does not silently rewrite the city.

## Temporal forecasting methodology

Target-date partitions reserve the last 60 days for test and the preceding 60 days for validation. Exact location-and-calendar joins create lags, so gaps never masquerade as one-day history. Rolling features exclude the current row. Imputation and scaling fit on training rows only. The validation period selects individual estimators, ensemble members and inverse-RMSE weights. Split-conformal intervals use validation residuals. The test period supplies final reporting only.

## Exploratory analysis

The report shows temperature and positive-precipitation distributions, reporting-location coverage beside pooled temperature, and sampled-city maps. Pooled sharp changes can reflect changing location composition.

## Anomaly detection

Robust location-month MAD flags complement a multivariate Isolation Forest. The 1% contamination setting defines a review budget, not labeled anomaly accuracy. The Isolation Forest flags 750 of 75,000 sampled rows.

## Temperature results

| horizon_days | model | n | mae | rmse | r2 | mase |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | hist_gradient_boosting | 11335 | 1.635 | 2.636 | 0.860 | 0.165 |
| 3 | validation_weighted_ensemble | 11360 | 1.758 | 2.758 | 0.847 | 0.176 |
| 7 | validation_weighted_ensemble | 11360 | 1.822 | 2.798 | 0.843 | 0.182 |

These rows are exploratory lowest test RMSE summaries and never drive model selection. The validation-selected test-performance table appears in the published metrics folder.

## Precipitation results

| horizon_days | model | n | mae | rmse | r2 | mase | rain_f1 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | validation_weighted_ensemble | 11335 | 0.214 | 1.073 | 0.025 | 0.938 | 0.535 |
| 3 | validation_weighted_ensemble | 11360 | 0.217 | 1.074 | 0.022 | 0.953 | 0.530 |
| 7 | hist_gradient_boosting | 11360 | 0.204 | 1.084 | 0.013 | 0.898 | 0.554 |

Temperature errors use degrees Celsius and precipitation errors use millimeters per supplied snapshot. The report never averages or plots these unit-bearing errors on the same axis.

## Ensemble versus baseline and individual models

| target | horizon_days | n | rmse | persistence_rmse | ensemble_rmse_improvement_vs_persistence_percent | best_individual | best_individual_rmse | ensemble_rmse_improvement_vs_best_individual_percent |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| temperature_celsius | 1 | 11335 | 2.656 | 3.325 | 20.135 | hist_gradient_boosting | 2.636 | -0.756 |
| temperature_celsius | 3 | 11360 | 2.758 | 3.558 | 22.475 | hist_gradient_boosting | 2.761 | 0.104 |
| temperature_celsius | 7 | 11360 | 2.798 | 3.677 | 23.913 | hist_gradient_boosting | 2.802 | 0.167 |
| precip_mm | 1 | 11335 | 1.073 | 1.496 | 28.296 | ridge | 1.073 | 0.004 |
| precip_mm | 3 | 11360 | 1.074 | 1.477 | 27.334 | hist_gradient_boosting | 1.074 | 0.045 |
| precip_mm | 7 | 11360 | 1.085 | 1.542 | 29.639 | hist_gradient_boosting | 1.084 | -0.067 |

Positive improvement means lower ensemble RMSE. The table preserves the published retrospective scores. Persistence is scored on rows with a valid lag, while the ensemble can score additional rows. Use the matched-row comparison in the executive summary for the one-day baseline comparison. At three and seven days, the full-period temperature ensemble improves on the strongest individual by 0.10% and 0.17%. The precipitation ensemble trails the strongest individual slightly at seven days.

## Statistical and deep learning results

ETS and ARIMA use a representative single location and therefore remain outside global rankings. The compact LSTM uses 14-day location-safe sequences, five inputs, train-only scaling, 5,537 parameters, 4 epochs and `cpu` hardware. It records 2.490 °C RMSE on 3,596 sequences. On exactly those origins and locations, persistence records 2.789 °C RMSE, so the LSTM improves RMSE by 10.7%. This separate population does not establish superiority over the global tabular benchmark.

## Prediction intervals

The one-day temperature ensemble's nominal 90% split-conformal interval covers 90.1% of held-out targets. Coverage reports empirical reliability, not a guarantee for future operational use.

## Explainability

Permutation importance uses validation rows. SHAP supplies a model-specific second view. Both rank lagged or rolling temperature history highly for one-day temperature. Importance describes predictive association, not physical causation.

## Climate and seasonal analysis

The 29-month window supports seasonal pattern analysis and available-period weather variability. It cannot establish long-term climate change. Country and continent summaries reflect sampled locations and observation counts rather than area-weighted national or continental means.

## Environmental and geospatial analysis

The strongest absolute pooled Spearman association is -0.411 between `humidity` and `air_quality_Ozone` (n=170,511). The corresponding within-location demeaned Pearson analysis reduces stable geographic confounding. Neither analysis supports causal claims. Maps show sampled coordinates without spatial interpolation.

## Discussion, limitations, and conclusion

Target-date partitions can include early test origins during validation. See [the scientific audit](../docs/FINAL_SCIENTIFIC_AUDIT.md#final-assessment-scope-review) for the origin-date sensitivity check and the pooled MASE scale limitation.

The verified results show useful short-horizon temperature skill and modest precipitation R². Sampling heterogeneity, API snapshot semantics, sparse extremes, source air-quality units, and a short time span constrain interpretation. The system supports retrospective research and reviewer exploration, not emergency warning or consequential operational decisions. The final audit confirms leakage-safe partitioning, unit-correct figures, validation-only ensemble weighting, matched-population LSTM comparison, and reproducible artifacts.

## Reproducibility

Create Python 3.10 environment, install `requirements.txt` and the editable package, run `python scripts/download_dataset.py`, verify the checksum, then run the pipeline and artifact scripts documented in README. A tracked lightweight reviewer mode opens the dashboard without raw or ignored Parquet data. Kaggle updates after version 1106 will not reproduce identical metrics unless the checksum-pinned snapshot remains available.

## References

1. Elgiriyewithana, N. Global Weather Repository. Kaggle, version 1106. https://www.kaggle.com/datasets/nelgiriyewithana/global-weather-repository
2. Product Manager Accelerator. Official site. https://www.pmaccelerator.io/
3. Hyndman, R. J., and Athanasopoulos, G. Forecasting: Principles and Practice, 3rd ed. OTexts, 2021.
4. Lundberg, S. M., and Lee, S. I. A Unified Approach to Interpreting Model Predictions. NeurIPS, 2017.
5. Liu, F. T., Ting, K. M., and Zhou, Z. H. Isolation Forest. IEEE ICDM, 2008.
