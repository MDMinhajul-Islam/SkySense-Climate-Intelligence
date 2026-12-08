# Live deployment

Verified on 8 December 2026.

## Public application

- URL: <https://skysense-climate-intelligence.streamlit.app/>
- Hosting: Streamlit Community Cloud, free tier
- GitHub source: <https://github.com/MDMinhajul-Islam/SkySense-Climate-Intelligence>
- Repository/branch: `MDMinhajul-Islam/SkySense-Climate-Intelligence`, `main`
- Entry point: `dashboard/app.py`
- Python: 3.11, selected explicitly during deployment
- Automatic updates: enabled through the repository connection; changes pushed to `main` are detected by Community Cloud

## Startup and dependencies

Community Cloud starts the application from the repository root and resolves `dashboard/requirements.txt`, which contains only Streamlit, pandas, and Plotly. Training, notebook, API, deep-learning, and report-generation packages remain in the main reproducibility environment and are not installed for the dashboard. No Linux system packages, secrets, Kaggle credentials, raw-data download, GPU, or startup training are required.

The application loads tracked reviewer artifacts from the repository. Full ignored Parquet files are optional local research outputs and are not required by the public deployment.

Official references:

- [Community Cloud deployment](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)
- [Application dependencies](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies)
- [Resource limits](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app)
- [Status and platform limitations](https://docs.streamlit.io/deploy/streamlit-community-cloud/status)

## Assessment viewer and mobile contrast

The assessment viewer groups nine research topics. Forecasts and benchmarks share one section, climate and air quality share another, and geographic analysis has its own section. The report and video are the primary reviewer materials.

At 390 px with browser dark appearance, the earlier sidebar rendered text as `rgb(250, 250, 250)` over a CSS-forced `rgb(238, 242, 243)` background (approximately 1.08:1 contrast). The CSS override changed the sidebar background independently of Streamlit's foreground and widget colors. The root `.streamlit/config.toml` applies a consistent light theme to both surfaces and controls. The dashboard uses native sidebar and form components, wrapping plot headings, horizontal legends, and mobile page headings. [Before screenshot](evidence/mobile-before.png) · [After theme screenshot](evidence/mobile-after.png)

An unauthenticated Edge session opened all nine sections. The layout and sidebar were checked at 320, 390, 430, 768, and 1440 px in both browser appearances. Navigation text was `rgb(24, 40, 51)` on `rgb(238, 242, 245)` throughout, and the page showed no horizontal document overflow in those checks. The session also changed the weather variable, opened held-out predictions and the air quality analysis, selected SHAP, and completed downloads of the report, presentation and metrics CSV.

The final 390 px checks in Edge and Playwright WebKit used an iPhone 13 emulated viewport in both browser appearances. Both verified sidebar expand and collapse, the forecast section and held-out chart, and caption text `rgb(74, 90, 100)` against the light sidebar. Physical iPhone hardware was unavailable.

## Initial deployment verification

The following observations describe the initial release before the assessment navigation was grouped. The unauthenticated session opened the overview directly.

| Workflow | Live evidence verified |
|---|---|
| Research overview | Headline test table, measured RMSE values, sample sizes, reporting-coverage chart, and retrospective-use caveats rendered. |
| Dataset and data quality | Pinned version 1106, 170,928 rows, SHA-256 provenance, cleaning decisions, physical-range chart, and location-coverage chart rendered. |
| Weather exploration | Variable, continent, and date controls rendered; changing temperature to precipitation updated distribution units to `mm (snapshot)` and refreshed the geographic map. |
| Anomaly detection | Isolation Forest and multi-method review controls, 750-point anomaly map, and review table rendered with the unlabeled-event caveat. |
| Climate analysis | Monthly continental temperature curves rendered with the 29-month, non-attribution limitation. |
| Environmental intelligence | Pooled/within-location controls, weather-pollutant matrix, PM2.5 map, source-unit caveat, and non-causal interpretation rendered. |
| Forecasting results | Target, horizon, and location selectors rendered; temperature and precipitation views showed held-out observations, ensemble predictions, and 90% intervals with explicit retrospective labeling. |
| Model benchmarking | Temperature RMSE chart rendered separately from precipitation; persistence, rolling mean, Ridge, Random Forest, HistGradientBoosting, and validation-weighted ensemble results were available with unit-correct axes. |
| Explainable AI | Permutation and SHAP controls both rendered measured feature-importance charts; compact-LSTM training history and separate-population caveat rendered. |
| Research findings and downloads | Executive findings, report, presentation, and measured-metrics download controls rendered; notebook, source, scientific-audit, and model-evaluation links were present. |

Additional checks:

- Plotly charts exposed zoom, pan, reset, fullscreen, and PNG controls.
- Geographic maps rendered for weather, anomaly, and environmental views.
- Forecast target selection updated the plot and units without model training.
- Report, presentation, and model-metrics download buttons were activated successfully in the public application.
- A 390×844 responsive viewport retained navigation, research content, tables, and chart controls; metric-value contrast was then hardened explicitly in the application CSS.
- No startup exception, missing-artifact message, broken control, authentication requirement, or model-training delay was observed.

## Hosting limitations

Community Cloud is a free assessment-compatible service. Streamlit documents shared, changeable resource limits (approximately 0.078–2 CPU cores, 690 MB–2.7 GB memory, and up to 50 GB storage as of its published limits), possible throttling, and United States hosting. The service is appropriate for reviewer access, not an operational forecasting SLA. The application therefore uses compact tracked artifacts and caching and makes no live-weather, emergency, or long-term climate-attribution claim.

## Attribution

This deployment preserves the PM Accelerator Basic and Advanced Data Science Assessment attribution and identifies the work as an independent assessment by Md. Minhajul Islam; no sponsorship or endorsement is implied.
