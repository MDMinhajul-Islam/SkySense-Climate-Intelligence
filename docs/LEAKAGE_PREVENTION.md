# Leakage prevention

Generated from the verified 2026-12-08 research run. Numerical claims trace to artifacts under `reports/`.

Partitions use the forecast target date. Training labels precede validation labels, and validation labels precede test labels. Rolling windows shift by one day before aggregation. Pipelines fit imputers and scalers on training data only. Model selection, conformal residual calibration and ensemble weights use validation data. Permutation and SHAP artifacts use validation samples. Tests assert boundary separation and exact horizon alignment.
