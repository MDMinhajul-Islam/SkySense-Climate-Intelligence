# Assessment traceability

| Requirement | Verified artifact |
|---|---|
| Cleaning and missing values | `src/skysense/data.py`, `reports/tables/cleaning_report.json` |
| Last-updated time series | `date` derived from `last_updated`, run manifest |
| Temperature and precipitation EDA | `reports/figures/temperature_precipitation_distributions.png` |
| Basic and advanced forecasting | `reports/metrics/model_metrics.csv` |
| Anomaly detection | `data/processed/anomaly_results.parquet` |
| Ensemble and intervals | model metadata and test predictions |
| Climate patterns | seasonal and latitude tables |
| Air quality | environmental associations table |
| Feature importance | permutation and SHAP tables |
| Spatial analysis | country table and global map |
| Dashboard | `dashboard/app.py` |
| Report | PDF and Markdown under `reports/` |
| Presentation | editable PPTX under `presentation/` |
| Tests | `tests/` and coverage output |
| Cross-platform API import | packaged `api` module, CI import from `$RUNNER_TEMP`, `tests/test_imports.py` |
| Unit-safe benchmark visuals | separate temperature (°C) and precipitation (mm) MAE/RMSE figures |
| Validation-only selection audit | `validation_selected_test_performance.csv`, exploratory test-minimum table labeled non-selective |
| Geographic mapping audit | zero unmapped retained rows; reviewed alias table in `src/skysense/data.py` |
| Matched LSTM baseline | LSTM and persistence on identical 3,596-row sequence test population plus loss curve |
| Clean-clone dashboard | tracked reviewer samples, explicit fallback loader, missing-artifact tests |
| Final scientific audit | `FINAL_SCIENTIFIC_AUDIT.md` |
