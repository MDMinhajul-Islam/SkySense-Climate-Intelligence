# Reproducibility

Generated from the verified 2026-12-08 research run. Numerical claims trace to artifacts under `reports/`.

Use Python 3.10 on Windows or Linux. Run `python scripts/download_dataset.py`, `python -m skysense.pipeline --config configs/fast.json`, `python scripts/run_deep_learning.py`, `python scripts/run_explainability.py`, `python scripts/generate_notebooks.py`, and `pytest --cov=skysense`. The raw CSV is checksum-verified and excluded from Git. Paths with spaces are supported by quoted PowerShell commands.
