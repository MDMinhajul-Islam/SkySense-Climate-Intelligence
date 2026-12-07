# SkySense contributor guide

- Treat `data/raw/GlobalWeatherRepository.csv` as immutable external data.
- Never commit raw data, credentials, virtual environments, or large model binaries.
- Use chronological validation and test partitions for forecasting; random splitting is prohibited for primary metrics.
- Fit preprocessing, ensemble weights, feature selection, and tuning on training/validation data only.
- Location lags and rolling windows must be calendar-aligned and shifted before aggregation.
- Numerical claims in documentation must come from generated artifacts in `reports/`.
- Run `python -m pytest` before committing implementation changes.
- The related `F:\projects\skysense-ai` repository is out of scope and must not be modified.

