# Dashboard design

The dashboard is an editorial research workspace rather than an operational weather product. A restrained typography and color system emphasizes traceability, units and limitations over decorative cards.

## Information architecture

The sidebar exposes ten workflows: Research overview; Dataset & quality; Global weather explorer; Anomaly investigation; Climate & seasonal patterns; Environmental intelligence; Forecasting laboratory; Model benchmarking; Explainable AI; and Findings & downloads.

Controls change the data view rather than acting as decoration. Forecast target, horizon and location update the held-out prediction chart. Benchmark target and metric filters preserve unit-correct axes. Anomaly and geographic views expose sample sizes and review semantics.

## Artifact modes

`dashboard/data_access.py` prefers full generated Parquet artifacts. When they are absent, it loads tracked reviewer samples and test predictions and labels the mode. Missing required files raise actionable errors. The dashboard never retrains models and never presents retrospective outputs as live forecasts.
