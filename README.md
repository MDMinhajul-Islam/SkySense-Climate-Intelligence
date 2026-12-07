# SkySense Climate Intelligence

[![CI](https://github.com/MDMinhajul-Islam/SkySense-Climate-Intelligence/actions/workflows/ci.yml/badge.svg)](https://github.com/MDMinhajul-Islam/SkySense-Climate-Intelligence/actions/workflows/ci.yml)

**Live research dashboard:** [skysense-climate-intelligence.streamlit.app](https://skysense-climate-intelligence.streamlit.app/)

SkySense is an evidence-first global weather forecasting and climate-intelligence research platform. It turns the daily-updated [Global Weather Repository](https://www.kaggle.com/datasets/nelgiriyewithana/global-weather-repository) into a reproducible chain of validated data, leakage-safe features, classical and deep-learning forecasts, anomaly detection, explainability, a dashboard, an API, notebooks, and research deliverables.

## Snapshot and headline results

The verified local snapshot is Kaggle dataset version **1106** (last updated 13 October 2026). It contains 170,928 source rows and 41 columns, covering 490 coordinate-level locations and 211 country/territory labels from 16 May 2024 through 13 October 2026. Cleaning retains 170,511 latest-per-location-date observations, consolidates 417 repeated intraday snapshots, converts 19 physical-range violations to missing values, and maps all retained rows to a continent after reviewed country-label normalization. The raw CSV is excluded from Git; its SHA-256 is `be39946635a451996421eaaacfba0d0b5727c6a599f3a57566f79ec2ac8ecb56`.

On the held-out temporal test period, the strongest temperature models achieve:

| Horizon | Best model | MAE (°C) | RMSE (°C) | R² |
|---:|---|---:|---:|---:|
| 1 day | HistGradientBoosting | 1.635 | 2.636 | 0.860 |
| 3 days | Validation-weighted ensemble | 1.758 | 2.758 | 0.847 |
| 7 days | Validation-weighted ensemble | 1.822 | 2.798 | 0.843 |

The one-day temperature ensemble records 2.656 °C RMSE versus 3.325 °C for persistence—a 20.1% reduction—with 90.1% empirical coverage for its nominal 90% conformal interval. HistGradientBoosting is slightly better at one day (2.636 °C; 0.76% lower RMSE), while ensemble gains over the best individual model at three and seven days are only 0.10% and 0.17%. Precipitation is substantially harder: the one-day ensemble has 1.073 mm RMSE and 0.535 rain-occurrence F1. A compact LSTM reaches 2.490 °C RMSE versus 2.789 °C for matched persistence (10.7% lower) on a separate 60-location sequence population; it is not compared directly with the global tabular test.

## Reproduce the research

Python 3.10 is recommended. Commands below assume PowerShell from the repository root.

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -e .
python scripts\download_dataset.py
python -m skysense.pipeline --config configs\fast.json
python scripts\run_deep_learning.py --config configs\fast.json
python scripts\run_explainability.py
python scripts\refresh_audit_artifacts.py
python scripts\generate_notebooks.py
python scripts\generate_report.py
python scripts\generate_documentation.py
python -m pytest --cov=skysense --cov-report=term-missing
```

`configs/fast.json` reproduces the assessed run on ordinary hardware. `configs/research.json` increases model/search budgets. All random components use seed 42, training-only preprocessing, calendar-aligned lag construction, and date-based validation/test boundaries.

## Run the interfaces

The public dashboard is deployed from `main` on Streamlit Community Cloud using `dashboard/app.py`, Python 3.11, and the lightweight `dashboard/requirements.txt` dependency set. It reads tracked reviewer artifacts and performs no startup training.

```powershell
streamlit run dashboard\app.py
uvicorn api.main:app --reload
```

The dashboard reads generated artifacts only; it does not retrain models. A full local run uses ignored Parquet files; a clean clone automatically uses the tracked reviewer samples and predictions, with clear provenance labels. The API uses the same full-Parquet/maintained-CSV fallback and exposes `/health`, `/metadata`, `/locations`, and `/forecast`. Forecast responses are explicitly labeled retrospective held-out predictions, not live operational forecasts.

## Repository map

```text
data/raw/          excluded source CSV
data/processed/    generated Parquet datasets and predictions
data/external/     optional external inputs
src/skysense/      reusable data, features, models, evaluation, and analysis code
scripts/           acquisition and reproducible build entry points
notebooks/         14 executed research notebooks
models/            local fitted estimators and portable metadata
experiments/       lightweight run manifests
reports/           metrics, figures, Markdown, and final PDF report
docs/              methodology, model card, data dictionary, and audit trail
dashboard/         Streamlit research explorer
api/               FastAPI prediction-artifact service
presentation/      editable research deck and source
tests/             data, leakage, model, interval, API, and artifact checks
```

## Methodological guardrails

- `last_updated` is an API update/snapshot timestamp. Rows are not mislabeled as daily averages, maxima, minima, or precipitation totals.
- Features for a prediction origin use only information available at or before that origin. Lags are calendar-aligned, so missing dates cannot silently become false one-day lags.
- Hyperparameters and ensemble weights are selected on the validation period only. The final test period is used once for reporting.
- Metrics include negative-temperature-safe MAE/RMSE/R²/MASE and precipitation occurrence scores; MAPE is not used for temperature.
- Conformal intervals are calibrated on validation residuals. Their empirical coverage is reported rather than assumed.
- Global pooled environmental correlations are paired with within-location analyses; neither is presented as causal evidence.

## Deliverables

- `reports/SkySense_Climate_Intelligence_Report.pdf` — final 14-page audited research report
- `presentation/SkySense_Research_Presentation.pptx` — editable 20-slide presentation with notes and native charts
- `docs/ASSESSMENT_CHECKLIST.md` — traceability from requested components to evidence
- `docs/MODEL_CARD.md` and `docs/KNOWN_LIMITATIONS.md` — intended use, risks, and boundaries
- `reports/metrics/model_metrics.csv` and `data/processed/test_predictions.parquet` — auditable measured outputs
- `demo/SkySense_Climate_Intelligence_Final_Demo.mp4` — verified 118-second narrated assessment demonstration with synthetic voice and English subtitles
- `demo/SkySense_Climate_Intelligence_No_Voice.mp4` — synchronized voice-over-free assessment demonstration
- `demo/VIDEO_VERIFICATION.md` — encoding, timing, evidence, and scientific-accuracy checks for both videos

## Limitations and responsible use

This is research software built from heterogeneous API snapshots, not a calibrated meteorological observing network. Geographic coverage is uneven; 17 one-row translated country/city pairings remain source-quality review flags even though continent mapping is complete; extreme rainfall is sparse; and apparent climate or air-quality relationships may reflect location, season, measurement, or sampling effects. The system must not be used for life-safety warnings, emergency management, agriculture, insurance, or other consequential decisions without authoritative data, operational validation, monitoring, and domain review.

The project was prepared as an independent assessment connected to [PM Accelerator](https://www.pmaccelerator.io/). No sponsorship, ownership, or endorsement is implied.

## License

Code is released under the MIT License. Dataset use remains subject to the source dataset's terms and provenance.
