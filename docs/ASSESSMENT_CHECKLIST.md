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
