# Known limitations

Generated from the verified 2026-12-08 research run. Numerical claims trace to artifacts under `reports/`.

The dataset is an API snapshot collection with varying observation time and location coverage. The 29-month span is insufficient for climate attribution. Snapshot precipitation may not equal a daily total. Country aliases now map every retained row to a continent, but 17 one-row translated country/city pairings remain source-quality review flags and are not independent ground truth. Unsupervised anomaly labels lack labels for sensitivity/specificity estimation. The dashboard forecast view is retrospective. Model errors can differ by region and extreme regime. Nominal 90% intervals are empirical split-conformal intervals, not guarantees. The LSTM uses a separate 60-location population and cannot be ranked directly against the global tabular models. The assessed PyTorch run was CPU-only.
