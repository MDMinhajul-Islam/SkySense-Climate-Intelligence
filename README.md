# SkySense Climate Intelligence

[![CI](https://github.com/MDMinhajul-Islam/SkySense-Climate-Intelligence/actions/workflows/ci.yml/badge.svg)](https://github.com/MDMinhajul-Islam/SkySense-Climate-Intelligence/actions/workflows/ci.yml)

**Md. Minhajul Islam** · Independent PM Accelerator Weather Trend Forecasting assessment, covering Basic and Advanced Data Science.

SkySense studies whether calendar-aligned weather history can improve temperature and precipitation forecasts at 1-, 3-, and 7-day horizons. It compares fitted models and a validation-weighted ensemble with simple baselines, examines how results change across horizons and evaluation populations, and explores seasonal, geographical, and air-quality patterns in the same source.

## Research deliverables

| Start here | What it contains |
|---|---|
| [Final research report](reports/SkySense_Climate_Intelligence_Report.pdf) | Study design, measured results, figures, and limitations |
| [Research presentation](presentation/SkySense_Research_Presentation.pptx) | A concise walkthrough of the study |
| [Original developer-voice demo](https://drive.google.com/file/d/1kpdYR836X_dR9r0k6W3hbyUyYlGuF9k6/view?usp=sharing) | Submitted demonstration of the source code and results |
| [Executed notebooks](notebooks/) · [Measured metrics](reports/metrics/model_metrics.csv) · [Saved test predictions](reports/metrics/test_predictions.csv) | Inspection and independent metric checks |
| [Scientific audit](docs/FINAL_SCIENTIFIC_AUDIT.md) · [Assessment evidence](docs/ASSESSMENT_CHECKLIST.md) | Matched-population evaluation, sensitivity analysis, and traceability |
| [Optional live dashboard](https://skysense-climate-intelligence.streamlit.app/) | Interactive view of published reviewer artifacts |

## Dataset

The checksum-pinned [Global Weather Repository](https://www.kaggle.com/datasets/nelgiriyewithana/global-weather-repository) snapshot is **Kaggle version 1106**, updated 13 October 2026. It contains **170,928 observations**, **41 fields**, **490 coordinate-level locations**, and **211 source country or territory labels** from **16 May 2024 to 13 October 2026**. Country labels are source categories and location coverage is uneven. The raw CSV is excluded from Git.

```text
GlobalWeatherRepository.csv
SHA-256 be39946635a451996421eaaacfba0d0b5727c6a599f3a57566f79ec2ac8ecb56
```

Cleaning retained **170,511** latest-per-location-date snapshots, consolidated **417** repeated intraday snapshots, and set **19** physical-range violations to missing. The [dataset profile](reports/tables/dataset_profile.json), [data dictionary](docs/DATA_DICTIONARY.md), and [cleaning audit](reports/tables/cleaning_report.json) record provenance, schema, and exclusions.

## Methods

- **Cleaning and exploration.** Parse `last_updated` as the API update timestamp, validate coordinates and physical ranges, and retain the latest observation for each location and date. Explore temperature, precipitation, coverage, and correlations. Seasonal location-level MAD and multivariate Isolation Forest identify candidate anomalies.
- **Features and fitting.** Join lags by location and calendar date and shift rolling windows before aggregation. Use chronological target-date partitions with 60 days for validation followed by 60 days for test. Exclude missing targets. Fit median imputation on training rows and standardize Ridge inputs using training statistics.
- **Forecasting and evaluation.** Compare persistence and rolling mean with Ridge, Random Forest, and HistGradientBoosting. ETS and ARIMA are separate single-location experiments. Validation RMSE determines model selection and inverse-RMSE ensemble weights. Validation residuals calibrate split-conformal intervals. Compare MAE and RMSE within each target and report rain-occurrence metrics separately.
- **Advanced analysis.** Describe monthly and geographical variation, compare pooled and within-location weather–pollutant correlations, map sampled locations, and use validation permutation importance and SHAP to describe fitted model behavior.

## Results

### One-day temperature on 11,167 shared test rows

| Model | RMSE (°C) |
|---|---:|
| Persistence | 3.325 |
| Validation-weighted ensemble | 2.651 |
| HistGradientBoosting | 2.635 |

The ensemble reduced RMSE by **20.3%** relative to persistence. HistGradientBoosting had the lowest RMSE in this comparison. The earlier **per-model** ensemble benchmark used 11,335 rows and recorded 2.656 °C RMSE. The nominal 90% interval covered 90.1% of that ensemble population. [Matched and origin-date analyses](docs/FINAL_SCIENTIFIC_AUDIT.md#final-assessment-scope-review)

### One-day precipitation and supplementary LSTM

| Evaluation population | Result |
|---|---|
| Precipitation ensemble, published per-model benchmark | 1.073 mm RMSE and 0.535 rain-occurrence F1 |
| One-day temperature LSTM, separate 60-location sequence population | 2.490 °C RMSE vs 2.789 °C for persistence on the same sequences |

See the [validation-selected test results](reports/metrics/validation_selected_test_performance.csv) for the remaining horizons and the [LSTM metrics](reports/metrics/deep_learning_metrics.json) for its distinct population and baseline.

## Research figures

![Observed temperature and positive precipitation distributions](reports/figures/temperature_precipitation_distributions.png)

| Figure | Reading guide |
|---|---|
| [Held-out temperature forecast](reports/figures/heldout_temperature_forecast.png) | Inspect a retrospective forecast and its interval |
| [Temperature model comparison](reports/figures/temperature_rmse_by_horizon.png) · [Precipitation model comparison](reports/figures/precip_mm_rmse_by_horizon.png) | Earlier per-model RMSE by horizon on separate unit scales |
| [Permutation importance](reports/figures/feature_importance.png) · [SHAP importance](reports/figures/shap_feature_importance.png) | Compare complementary views of feature contribution |
| [Global temperature map](reports/figures/global_temperature_map.png) | Show sampled locations and uneven geographic coverage |

## Quick reviewer mode

The report, executed notebooks, and measured metrics above can be opened directly on GitHub. The dashboard can run from tracked artifacts without the raw CSV, generated Parquet files, or model fitting. Its weather and anomaly samples are meant for inspection. Recalculate reported scores from the published predictions. [Reviewer artifact manifest](reports/reviewer/manifest.json)

Install [Git](https://git-scm.com/install/) and [Python 3.10](https://www.python.org/downloads/), the version used for the verified run and CI. From a terminal:

```bash
git clone https://github.com/MDMinhajul-Islam/SkySense-Climate-Intelligence.git
cd SkySense-Climate-Intelligence
```

**Windows PowerShell**

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If activation is unavailable, invoke `.\.venv\Scripts\python.exe` in place of `python` in the commands below.

**Linux or macOS**

```bash
python3.10 -m venv .venv
source .venv/bin/activate
```

**All platforms, from the repository root**

```bash
python -m pip install -r requirements.txt
python -m pip install -e .
python -m pip check
python -c "import skysense; from api.main import app; print(app.title)"
python -m pytest --cov=skysense --cov-report=term-missing
python -m streamlit run dashboard/app.py --server.address 127.0.0.1
```

Open `http://127.0.0.1:8501`. The sidebar reports “Published lightweight reviewer mode” on a clean clone. Windows and Linux have verification evidence. On macOS, the same commands apply subject to availability of the pinned dependency builds for the machine's architecture.

## Full research mode

From the activated environment, obtain `GlobalWeatherRepository.csv` from [Kaggle version 1106](https://www.kaggle.com/api/v1/datasets/download/nelgiriyewithana/global-weather-repository/GlobalWeatherRepository.csv?datasetVersionNumber=1106). These commands preserve any existing raw CSV and download only when the file is absent.

```powershell
if (!(Test-Path data/raw/GlobalWeatherRepository.csv)) {
    curl.exe --fail --location --output data/raw/GlobalWeatherRepository.csv 'https://www.kaggle.com/api/v1/datasets/download/nelgiriyewithana/global-weather-repository/GlobalWeatherRepository.csv?datasetVersionNumber=1106'
}
```

On Linux or macOS:

```bash
if [ ! -e data/raw/GlobalWeatherRepository.csv ]; then
    curl --fail --location --output data/raw/GlobalWeatherRepository.csv 'https://www.kaggle.com/api/v1/datasets/download/nelgiriyewithana/global-weather-repository/GlobalWeatherRepository.csv?datasetVersionNumber=1106'
fi
```

Verify the bytes on every platform before training:

```bash
python -c "from hashlib import sha256; from pathlib import Path; actual=sha256(Path('data/raw/GlobalWeatherRepository.csv').read_bytes()).hexdigest(); print(actual); assert actual=='be39946635a451996421eaaacfba0d0b5727c6a599f3a57566f79ec2ac8ecb56', 'Unexpected dataset snapshot'"
```

`python scripts/download_dataset.py` uses the unversioned file endpoint and can fetch a newer snapshot. Run the same checksum check after acquisition. If the pinned bytes are unavailable, use the committed reviewer evidence for this study and report any later run as a different data snapshot.

```bash
python -m skysense.pipeline --config configs/fast.json
python scripts/run_deep_learning.py --config configs/fast.json
python scripts/run_explainability.py
python scripts/refresh_audit_artifacts.py
python scripts/generate_notebooks.py
python scripts/generate_report.py
python -m pytest --cov=skysense --cov-report=term-missing
```

The pipeline performs validation, cleaning, feature engineering, model fitting, evaluation, and the tabular advanced analyses. The next commands run the supplementary LSTM, produce SHAP artifacts, refresh reviewer evidence, execute the notebooks, and generate the report. Run from the repository root so notebook paths resolve. Use a separate clone for reruns that regenerate tracked outputs.

The assessed configuration is `configs/fast.json`. Tree fitting, feature generation, statistical fitting, and explanation are the main work stages. As a planning estimate, use a multicore CPU, 16 GB RAM, and several GB of free disk for dependencies and generated artifacts. The published LSTM ran on CPU. Runtime varies with hardware and package builds. Full retraining was outside the clean-clone check. [Reproducibility record](docs/REPRODUCIBILITY.md)

## Notebook guide

The notebooks are executed views of the pipeline artifacts. The order below matches the notebook generator.

| Notebook | Purpose |
|---|---|
| [01 Data understanding](notebooks/01_data_understanding.ipynb) | Scope, schema, coverage, and provenance |
| [02 Data cleaning](notebooks/02_data_cleaning.ipynb) | Validations, missingness, and snapshot consolidation |
| [03 Exploratory data analysis](notebooks/03_exploratory_data_analysis.ipynb) | Weather distributions and descriptive statistics |
| [04 Anomaly detection](notebooks/04_anomaly_detection.ipynb) | Seasonal MAD and Isolation Forest evidence |
| [05 Feature engineering](notebooks/05_feature_engineering.ipynb) | Calendar lags, rolling features, and feature manifest |
| [06 Baselines and statistics](notebooks/06_baseline_and_statistical_models.ipynb) | Persistence, rolling history, ETS, and ARIMA |
| [07 Machine learning forecasting](notebooks/07_machine_learning_forecasting.ipynb) | Ridge, Random Forest, and HistGradientBoosting |
| [08 Deep learning forecasting](notebooks/08_deep_learning_forecasting.ipynb) | Supplementary LSTM with a matched baseline |
| [09 Ensemble forecasting](notebooks/09_ensemble_forecasting.ipynb) | Validation weighting and interval evidence |
| [10 Model evaluation](notebooks/10_model_evaluation.ipynb) | Target-specific test metrics |
| [11 Climate analysis](notebooks/11_climate_analysis.ipynb) | Available-period seasonality |
| [12 Environmental analysis](notebooks/12_environmental_analysis.ipynb) | Weather and air-quality associations |
| [13 Geospatial analysis](notebooks/13_geospatial_analysis.ipynb) | Location maps and geographic comparisons |
| [14 Explainability](notebooks/14_explainable_ai.ipynb) | Permutation importance and SHAP summaries |

## Repository structure

```text
src/skysense/     research pipeline, features, models, and evaluation
scripts/          dataset acquisition and research artifact builders
configs/          experiment configuration
notebooks/        executed Jupyter notebooks
reports/          report, figures, metrics, audit tables, reviewer artifacts
experiments/      experiment and feature manifests
models/           tracked model metadata and ignored fitted binaries
presentation/     research slides
tests/            data, features, evaluation, artifact and interface tests
docs/             methodology, scientific audit and reproduction notes
dashboard/       optional research viewer
api/             optional interface
data/            local raw and generated data paths
```

## Testing and scientific limits

The suite covers data validation, calendar-safe features, split separation, model evaluation, report artifacts, and clean reviewer artifact loading. The audit documents where matched-prediction samples differ from per-model observations and records the forecast-origin sensitivity check. [Latest CI](https://github.com/MDMinhajul-Islam/SkySense-Climate-Intelligence/actions/workflows/ci.yml) · [Verification record](docs/REPRODUCIBILITY.md)

- `last_updated` records when the API snapshot was updated. Snapshot measurements may differ from daily means or extremes, and precipitation is the supplied snapshot value rather than a confirmed daily total.
- Approximately 29 months of uneven location coverage support seasonal and available-period weather analysis. Long-term climate attribution needs more evidence. Weather–pollutant correlations are observational and anomaly flags have no ground-truth labels.
- Forecast scores come from retrospective evaluation. Early test origins can overlap the validation window because partitions use target dates. Pooled MASE can compare successive targets across locations, so the headline comparison uses RMSE on matched rows. [Limitations and sensitivity](docs/FINAL_SCIENTIFIC_AUDIT.md#final-assessment-scope-review)

## License and attribution

Code is licensed under [MIT](LICENSE). Dataset use and redistribution follow the [Kaggle source terms](https://www.kaggle.com/datasets/nelgiriyewithana/global-weather-repository). Forecasting, SHAP, and anomaly-detection references are listed in the [research report](reports/SkySense_Climate_Intelligence_Report.md#references).

This is an independent submission for the PM Accelerator assessment. PMA Kids describes its mission as breaking down financial barriers and achieving educational fairness. The project has no institutional endorsement. [PM Accelerator](https://www.pmaccelerator.io/)
