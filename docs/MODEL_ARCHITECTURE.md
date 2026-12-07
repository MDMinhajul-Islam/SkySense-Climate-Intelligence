# Model architecture

Generated from the verified 2026-12-08 research run. Numerical claims trace to artifacts under `reports/`.

Baselines: persistence and 30-day historical mean. Global ML: Ridge with train-fitted median imputation and scaling, histogram gradient boosting, and random forest. Statistical models: additive weekly exponential smoothing and ARIMA(2,1,2) for a representative well-covered location. Deep learning: a 14-day, five-variable LSTM with a 32-unit recurrent state and early checkpoint selection. Ensemble: inverse-validation-RMSE weighting across the three ML families.
