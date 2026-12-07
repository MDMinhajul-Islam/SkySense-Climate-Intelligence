# Known limitations

Generated from the verified 2026-12-08 research run. Numerical claims trace to artifacts under `reports/`.

The dataset is an API snapshot collection with varying observation time and location coverage. The 29-month span is insufficient for climate attribution. Snapshot precipitation may not equal a daily total. Unsupervised anomaly labels lack ground truth. The simulator is retrospective. Model errors can differ by region and extreme regime. The current PyTorch wheel is CPU-only in the isolated environment despite available NVIDIA hardware.
