# SkySense Climate Intelligence

[![CI](https://github.com/MDMinhajul-Islam/SkySense-Climate-Intelligence/actions/workflows/ci.yml/badge.svg)](https://github.com/MDMinhajul-Islam/SkySense-Climate-Intelligence/actions/workflows/ci.yml)

Md. Minhajul Islam · PM Accelerator Data Science Technical Assessment, Weather Trend Forecasting

This study addresses both assessment tracks. It uses the [Global Weather Repository](https://www.kaggle.com/datasets/nelgiriyewithana/global-weather-repository/code) to evaluate temperature and precipitation forecasts at 1, 3, and 7 days and analyze weather, air quality, anomalies, and regional patterns.

- [Final research report](reports/SkySense_Climate_Intelligence_Report.pdf)
- [Watch the 1:58 assessment demo](https://cdn.jsdelivr.net/gh/MDMinhajul-Islam/SkySense-Climate-Intelligence@assessment-final-v1/demo/SkySense_Climate_Intelligence_Final_Demo.mp4) · [GitHub copy](demo/SkySense_Climate_Intelligence_Final_Demo.mp4) · [Silent edition](demo/SkySense_Climate_Intelligence_No_Voice.mp4) · [Narration script](demo/NARRATION_SCRIPT.md)
- [Assessment evidence by requirement](docs/ASSESSMENT_CHECKLIST.md) · [Executed notebooks](notebooks/) · [Python source](src/skysense/) · [Measured results and figures](reports/) · [Requirements](requirements.txt)

The demo shows held-out results and walks through the Python source for cleaning, temporal features, and ensemble weighting. It uses disclosed synthetic English narration and burned-in English subtitles.

## Snapshot and headline results

The verified local snapshot is Kaggle dataset version **1106** (last updated 13 October 2026). It contains 170,928 source rows and 41 columns, covering 490 coordinate-level locations and 211 country/territory labels from 16 May 2024 through 13 October 2026. Cleaning retains 170,511 latest-per-location-date observations, consolidates 417 repeated intraday snapshots, converts 19 physical-range violations to missing values, and maps all retained rows to a continent after reviewed country-label normalization. The raw CSV is excluded from Git; its SHA-256 is `be39946635a451996421eaaacfba0d0b5727c6a599f3a57566f79ec2ac8ecb56`.

On the held-out temporal test period, the strongest temperature models achieve:

| Horizon | Best model | MAE (°C) | RMSE (°C) | R² |
|---:|---|---:|---:|---:|
| 1 day | HistGradientBoosting | 1.635 | 2.636 | 0.860 |
| 3 days | Validation-weighted ensemble | 1.758 | 2.758 | 0.847 |
| 7 days | Validation-weighted ensemble | 1.822 | 2.798 | 0.843 |

On 11,167 shared one-day temperature test rows, the ensemble achieved 2.651 °C RMSE, a 20.3% reduction from persistence at 3.325 °C. HistGradientBoosting was slightly better at 2.635 °C on those same rows. On the published full ensemble population, the nominal 90% conformal interval covered 90.1% of observations. The one-day precipitation ensemble had 1.073 mm RMSE and 0.535 rain-occurrence F1. The supplementary LSTM reached 2.490 °C RMSE versus 2.789 °C for matched persistence on a separate 60-location sequence population.

These are retrospective target-date scores. The earlier per-model benchmark reports 2.656 °C for the one-day ensemble on 11,335 rows. The report, dashboard, presentation, and demo distinguish that benchmark from the matched comparison. At seven days, the small temperature difference depends on origin and row eligibility. Use MAE and RMSE for headline comparisons because the published pooled MASE scale can cross locations. [Evaluation boundary and sensitivity results](docs/FINAL_SCIENTIFIC_AUDIT.md#final-assessment-scope-review)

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

## Methods and advanced analyses

The pipeline parses the source `last_updated` timestamp and keeps the latest record for each location and calendar date. Physically invalid values become missing, missing forecast targets are excluded, and global forecasts use train-fitted median imputation. Ridge also uses train-fitted standardization. Calendar-aligned features prevent missing dates from becoming false lags, and rolling windows exclude future observations. Target dates reserve the final 60 days for test and the prior 60 days for validation.

Persistence and a rolling mean provide basic baselines. Ridge, Random Forest, and HistGradientBoosting share target-specific global test populations. Validation RMSE determines model selection and ensemble weights, while validation residuals calibrate prediction intervals. ETS and ARIMA are separate single-location experiments. The compact LSTM is supplementary and uses its own matched baseline.

The notebooks cover temperature and precipitation distributions, trends and correlations, robust seasonal outliers and Isolation Forest, continental seasonality, weather–pollutant associations, permutation importance and SHAP, and country and continent comparisons with mapped sampling locations.

## Optional dashboard

The [optional research viewer](https://skysense-climate-intelligence.streamlit.app/) reads tracked reviewer artifacts. The report, notebooks and measured results are available directly from this repository.

```powershell
streamlit run dashboard\app.py
```

A clean clone uses tracked reviewer samples and predictions. A full local research run can also use the generated Parquet files. [Deployment notes](docs/LIVE_DEPLOYMENT.md)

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
- [Supplementary research presentation](presentation/SkySense_Research_Presentation.pptx) — existing deck with an overview of the earlier dashboard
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
