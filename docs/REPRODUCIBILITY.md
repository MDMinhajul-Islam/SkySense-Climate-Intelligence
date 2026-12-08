# Reproducibility

Use the [reviewer setup](../README.md#quick-reviewer-mode) to inspect the published outputs, or follow [full research mode](../README.md#full-research-mode) to rebuild them from Kaggle version 1106. `requirements.txt` records the direct dependencies, and `configs/fast.json` records the assessed experiment configuration.

## Clean-clone verification

On Windows with Python 3.10.9, a fresh environment installed `requirements.txt` and the project in editable mode. `python -m pip check` reported no broken requirements. The API and research package imported successfully. `python -m pytest --cov=skysense --cov-report=term-missing` passed all 20 tests, with 39% branch-aware coverage and an upstream FastAPI telemetry deprecation warning. [GitHub Actions](https://github.com/MDMinhajul-Islam/SkySense-Climate-Intelligence/actions/workflows/ci.yml) runs the suite on Ubuntu with Python 3.10.

The Streamlit server started from the clean clone without the raw CSV or local Parquet outputs. The published archive includes the readable report, presentation, 14 executed notebooks and saved test predictions. Recalculation from the saved one-day temperature predictions found 11,167 common rows and a 20.3% RMSE reduction for the ensemble versus persistence. [Scientific audit](FINAL_SCIENTIFIC_AUDIT.md#final-assessment-scope-review)

The version-specific Kaggle endpoint returned the expected 45,066,643-byte CSV with SHA-256 `be39946635a451996421eaaacfba0d0b5727c6a599f3a57566f79ec2ac8ecb56`. Full training and SHAP regeneration were outside this verification. Exact repeated results depend on the pinned source bytes, dependency builds and execution environment.
