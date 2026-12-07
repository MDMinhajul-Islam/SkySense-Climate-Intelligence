# Reproducibility

Generated from the verified 2026-12-08 research run. Numerical claims trace to artifacts under `reports/`.

Use Python 3.10 on Windows or Linux. Install with `python -m pip install -r requirements.txt` and `python -m pip install -e .`; both `skysense` and `api` are explicit installable packages. Run `python scripts/download_dataset.py`, `python -m skysense.pipeline --config configs/fast.json`, `python scripts/run_deep_learning.py`, `python scripts/run_explainability.py`, `python scripts/refresh_audit_artifacts.py`, `python scripts/generate_notebooks.py`, and `python -m pytest --cov=skysense`. The raw CSV is checksum-pinned to Kaggle version 1106 and excluded from Git. A clean clone can run the dashboard and API from tracked reviewer/CSV artifacts; full Parquet files are generated locally and preferred when present. CI verifies imports from outside the checkout before executing the cross-platform suite. Paths with spaces are supported by quoted PowerShell commands.
