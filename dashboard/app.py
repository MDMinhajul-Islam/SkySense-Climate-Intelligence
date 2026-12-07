from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

try:  # Package import in tests; local import when Streamlit executes this file directly.
    from dashboard.data_access import ArtifactUnavailableError, ROOT, load_artifacts
except ModuleNotFoundError:
    from data_access import ArtifactUnavailableError, ROOT, load_artifacts


st.set_page_config(page_title="SkySense Research Workspace", page_icon="◉", layout="wide")
st.markdown("""
<style>
:root {--ink:#182833;--muted:#5d6d77;--rule:#d5dde1;--paper:#fbfcfc;--blue:#176b87;--rust:#b55d3d;}
.stApp {background:var(--paper); color:var(--ink)}
.block-container {max-width:1420px; padding-top:2.2rem; padding-bottom:4rem}
h1 {font-family:Georgia,serif; font-weight:600; letter-spacing:-.03em; color:var(--ink); margin-bottom:.15rem}
h2,h3 {font-weight:600; letter-spacing:-.015em; color:var(--ink)}
[data-testid="stSidebar"] {background:#eef2f3; border-right:1px solid var(--rule)}
[data-testid="stMetric"] {background:transparent; border-top:2px solid var(--ink); padding:.7rem 0 0 0}
[data-testid="stMetricLabel"] {color:var(--muted); text-transform:uppercase; letter-spacing:.06em; font-size:.72rem}
[data-testid="stMetricValue"] {color:var(--ink) !important}
.audit-note {border-left:3px solid var(--rust); padding:.7rem 1rem; color:var(--muted); background:#f7f3f0}
.eyebrow {text-transform:uppercase; letter-spacing:.12em; color:var(--blue); font-weight:700; font-size:.72rem}
hr {border:none; border-top:1px solid var(--rule); margin:1.4rem 0}
</style>
""", unsafe_allow_html=True)

COLORS = ["#176b87", "#b55d3d", "#587a68", "#7e6a93", "#c18b3f", "#71828b"]


@st.cache_data(show_spinner="Loading verified research artifacts…")
def artifacts():
    return load_artifacts()


def finish_figure(fig, caption: str | None = None):
    fig.update_layout(template="plotly_white", colorway=COLORS, font={"family": "Arial", "color": "#182833"},
                      title_font={"family": "Arial", "size": 18}, margin=dict(l=30, r=25, t=65, b=35),
                      legend_title_text="")
    st.plotly_chart(fig, width="stretch")
    if caption:
        st.caption(caption)


try:
    data = artifacts()
except ArtifactUnavailableError as exc:
    st.error(str(exc)); st.stop()

weather, predictions, metrics = data["weather"], data["predictions"], data["metrics"]
st.sidebar.markdown("<div class='eyebrow'>SkySense / research release</div>", unsafe_allow_html=True)
page = st.sidebar.radio("Workspace", [
    "Research overview", "Dataset & quality", "Global weather explorer", "Anomaly investigation",
    "Climate & seasonal patterns", "Environmental intelligence", "Forecasting laboratory",
    "Model benchmarking", "Explainable AI", "Findings & downloads",
])
st.sidebar.divider()
st.sidebar.caption(data["mode"])
st.sidebar.caption("Snapshot ends 13 Oct 2026 · retrospective research only")

st.markdown("<div class='eyebrow'>PM Accelerator · Advanced Data Science Assessment</div>", unsafe_allow_html=True)
st.title(page)

if page == "Research overview":
    st.write("A reproducible investigation of global API weather snapshots, leakage-safe multi-horizon forecasting, anomalies, environmental associations, and spatial patterns.")
    cols = st.columns(4)
    cols[0].metric("Clean daily snapshots", f"{data['cleaning']['after_rows']:,}")
    cols[1].metric("Coordinate locations", f"{data['profile']['unique_locations']:,}")
    cols[2].metric("Source fields", f"{data['profile']['features']}")
    cols[3].metric("Verified Kaggle version", f"{data['profile'].get('kaggle_version', 'checksum pinned')}")
    st.markdown("<div class='audit-note'>Records are latest API snapshots per location and calendar date—not daily means, extrema, or precipitation totals. The 29-month period supports weather and seasonal analysis, not climate-change attribution.</div>", unsafe_allow_html=True)
    st.subheader("Headline evidence")
    temp = metrics[(metrics.partition.eq("test")) & metrics.target.eq("temperature_celsius")]
    best = temp.loc[temp.groupby("horizon_days").rmse.idxmin(), ["horizon_days", "model", "n", "mae", "rmse", "r2"]]
    st.dataframe(best.rename(columns={"horizon_days":"Horizon (days)","model":"Exploratory lowest test RMSE","n":"Test n","mae":"MAE (°C)","rmse":"RMSE (°C)","r2":"R²"}), hide_index=True, width="stretch")
    st.caption("The table is an exploratory test-set summary. Prospective model selection and ensemble weights use validation data only.")
    daily = weather.groupby("date", as_index=False).agg(temperature_celsius=("temperature_celsius","mean"), locations=("location_id","nunique"))
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=daily.date, y=daily.temperature_celsius, name="Available-location mean", line={"color":COLORS[1]}))
    fig.add_trace(go.Scatter(x=daily.date, y=daily.locations, name="Reporting locations", yaxis="y2", line={"color":COLORS[0],"width":1}, fill="tozeroy", opacity=.22))
    fig.update_layout(title="Temperature context with reporting-location coverage", yaxis_title="Temperature (°C)", yaxis2={"title":"Locations","overlaying":"y","side":"right"})
    finish_figure(fig, "Sharp pooled changes may reflect which locations reported on a date; this is not an area-weighted global index.")

elif page == "Dataset & quality":
    p, c = data["profile"], data["cleaning"]
    left, right = st.columns([1, 1.6])
    with left:
        st.subheader("Pinned source snapshot")
        st.code(f"Kaggle version: {p.get('kaggle_version')}\nPublished: {p.get('kaggle_last_updated_utc')}\nRows: {p['observations']:,}\nSHA-256:\n{p['sha256']}")
        st.subheader("Cleaning decisions")
        st.write(f"{c['rows_removed']:,} repeated intraday snapshots consolidated; {sum(c['physical_range_violations_set_missing'].values()):,} physical-range violations set missing; {c['unmapped_continent_rows']:,} continent labels remain unmapped after reviewed translations.")
    with right:
        violations = pd.Series(c["physical_range_violations_set_missing"]).sort_values(ascending=True)
        violations = violations[violations.gt(0)]
        finish_figure(px.bar(x=violations.values, y=violations.index, orientation="h", title="Physical-range corrections", labels={"x":"Values set missing","y":"Field"}))
    coverage = data["coverage"]
    finish_figure(px.histogram(coverage, x="coverage_percent", nbins=30, title="Calendar coverage across locations", labels={"coverage_percent":"Observed calendar coverage (%)"}), f"n={len(coverage):,} coordinate-level locations. Coverage means presence of a daily API snapshot, not station completeness.")

elif page == "Global weather explorer":
    cols = st.columns(3)
    variable = cols[0].selectbox("Variable", ["temperature_celsius","precip_mm","humidity","wind_kph","pressure_mb","air_quality_PM2.5"])
    continents = cols[1].multiselect("Continent", sorted(weather.continent.dropna().unique()), default=sorted(weather.continent.dropna().unique()))
    date_range = cols[2].date_input("Date range", value=(weather.date.min().date(), weather.date.max().date()), min_value=weather.date.min().date(), max_value=weather.date.max().date())
    subset = weather[weather.continent.isin(continents)]
    if len(date_range) == 2:
        subset = subset[subset.date.between(pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1]))]
    units = {"temperature_celsius":"°C","precip_mm":"mm (snapshot)","humidity":"%","wind_kph":"km/h","pressure_mb":"mb","air_quality_PM2.5":"source units"}
    finish_figure(px.histogram(subset, x=variable, color="continent", nbins=55, barmode="overlay", opacity=.58, title=f"Distribution of {variable.replace('_',' ')}", labels={variable:units[variable]}), f"Filtered n={len(subset):,} observations.")
    latest = subset[subset.date.eq(subset.date.max())]
    finish_figure(px.scatter_geo(latest, lat="latitude", lon="longitude", color=variable, hover_name="location_name", hover_data=["country"], projection="natural earth", title=f"Latest available filtered snapshot · {latest.date.max():%Y-%m-%d}"), "Points are sampled locations; no spatial interpolation or national representativeness is implied.")

elif page == "Anomaly investigation":
    anomalies = data["anomalies"]
    method = st.radio("Review population", ["Isolation Forest flags", "Multi-method flags", "All published review rows"], horizontal=True)
    if method == "Isolation Forest flags": anomalies = anomalies[anomalies.isolation_anomaly]
    elif method == "Multi-method flags": anomalies = anomalies[anomalies.anomaly_review_label.eq("multimethod_review")]
    finish_figure(px.scatter_geo(anomalies, lat="latitude", lon="longitude", color="isolation_score", hover_name="location_name", hover_data=["country","date"], projection="natural earth", title=f"Anomaly review map · n={len(anomalies):,}"), "Unsupervised review flags are not labeled-event accuracy estimates.")
    columns = [c for c in ["date","country","location_name","temperature_celsius","precip_mm","isolation_score","anomaly_review_label"] if c in anomalies]
    st.dataframe(anomalies.sort_values("isolation_score").head(100)[columns], hide_index=True, width="stretch")

elif page == "Climate & seasonal patterns":
    variable = st.selectbox("Seasonal measure", ["temperature_celsius", "precip_mm"])
    monthly = weather.assign(month=weather.date.dt.month).groupby(["continent","month"], as_index=False).agg(value=(variable,"mean"), n=("date","size"))
    unit = "°C" if variable == "temperature_celsius" else "mm per supplied snapshot"
    finish_figure(px.line(monthly, x="month", y="value", color="continent", markers=True, title=f"Monthly {variable.replace('_',' ')} pattern", labels={"month":"Calendar month","value":unit}), "Continental curves are observation-weighted sampled-location summaries, not area-weighted climate indices.")
    st.markdown("<div class='audit-note'>The available period is approximately 29 months. These results describe seasonal structure and weather variability; they cannot establish long-term climate change.</div>", unsafe_allow_html=True)

elif page == "Environmental intelligence":
    metric = st.radio("Association view", ["spearman_pooled","pearson_within_location_demeaned"], horizontal=True)
    pivot = data["environment"].pivot(index="weather_variable", columns="pollutant", values=metric)
    finish_figure(px.imshow(pivot, color_continuous_scale="RdBu_r", zmin=-1, zmax=1, text_auto=".2f", aspect="auto", title="Weather–pollutant association matrix", labels={"color":"Correlation"}), "Within-location demeaning reduces stable geographic confounding but does not establish causality.")
    date = weather.date.max(); snap = weather[weather.date.eq(date)]
    finish_figure(px.scatter_geo(snap, lat="latitude", lon="longitude", color="air_quality_PM2.5", hover_name="location_name", projection="natural earth", title=f"PM2.5 source values · {date:%Y-%m-%d}"), "Air-quality units and calibration follow the source repository; values are not converted to regulatory exposure estimates.")

elif page == "Forecasting laboratory":
    c1, c2, c3 = st.columns(3)
    target = c1.selectbox("Target", sorted(predictions.target.unique()))
    horizon = c2.selectbox("Horizon (days)", sorted(predictions[predictions.target.eq(target)].horizon_days.unique()))
    choices = predictions[predictions.target.eq(target) & predictions.horizon_days.eq(horizon)]
    labels = choices[["location_id","location_name","country"]].drop_duplicates().assign(label=lambda d: d.location_name + " · " + d.country)
    label = c3.selectbox("Location", sorted(labels.label))
    location = labels.loc[labels.label.eq(label), "location_id"].iloc[0]
    view = choices[choices.location_id.eq(location)].sort_values("target_date")
    unit = "°C" if target == "temperature_celsius" else "mm per supplied snapshot"
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=view.target_date, y=view.ensemble_upper_90, line={"width":0}, showlegend=False, hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=view.target_date, y=view.ensemble_lower_90, fill="tonexty", fillcolor="rgba(23,107,135,.15)", line={"width":0}, name="90% interval"))
    fig.add_trace(go.Scatter(x=view.target_date, y=view.target_value, name="Observed", line={"color":"#182833"}))
    fig.add_trace(go.Scatter(x=view.target_date, y=view.validation_weighted_ensemble, name="Retrospective ensemble", line={"color":COLORS[1]}))
    fig.update_layout(title=f"Held-out forecast · {label}", xaxis_title="Target date", yaxis_title=unit)
    finish_figure(fig, f"n={len(view):,}. Forecasts are retrospective and anchored to the historical dataset—not live weather guidance.")

elif page == "Model benchmarking":
    c1, c2 = st.columns(2)
    target = c1.selectbox("Target", ["temperature_celsius","precip_mm"])
    metric = c2.selectbox("Metric", ["rmse","mae","mase","r2"])
    test = metrics[metrics.partition.eq("test") & metrics.target.eq(target)]
    unit = {"rmse":"°C" if target.startswith("temperature") else "mm", "mae":"°C" if target.startswith("temperature") else "mm", "mase":"dimensionless", "r2":"dimensionless"}[metric]
    finish_figure(px.line(test, x="horizon_days", y=metric, color="model", markers=True, title=f"{target.replace('_',' ').title()} test {metric.upper()}", labels={"horizon_days":"Forecast horizon (days)",metric:f"{metric.upper()} ({unit})"}), f"Each horizon uses n={int(test.groupby('horizon_days').n.max().min()):,}–{int(test.groupby('horizon_days').n.max().max()):,} target-specific rows. Targets are never combined on a unit-bearing axis.")
    st.caption("Lowest test results are exploratory summaries. Ensemble composition and weights were frozen from validation RMSE before test evaluation.")
    st.dataframe(test.sort_values(["horizon_days",metric]), hide_index=True, width="stretch")

elif page == "Explainable AI":
    method = st.radio("Importance method", ["Permutation", "SHAP"], horizontal=True)
    source = data["importance"] if method == "Permutation" else data["shap"]
    target = st.selectbox("Target", sorted(source.target.unique()))
    horizon = st.selectbox("Horizon", sorted(source[source.target.eq(target)].horizon_days.unique()))
    value = "permutation_importance_mean" if method == "Permutation" else next(c for c in ["mean_absolute_shap","mean_abs_shap","mean_absolute_shap_value"] if c in source.columns)
    top = source[source.target.eq(target) & source.horizon_days.eq(horizon)].nlargest(18, value).sort_values(value)
    finish_figure(px.bar(top, x=value, y="feature", orientation="h", title=f"{method} importance · {target} · h={horizon}"), "Importance describes model sensitivity or attribution, not causal effect.")
    losses = data["deep_losses"]
    long = losses.melt("epoch", var_name="series", value_name="scaled_mse")
    finish_figure(px.line(long, x="epoch", y="scaled_mse", color="series", markers=True, title="Compact LSTM training history", labels={"scaled_mse":"Scaled MSE"}), "Validation loss selected the stored checkpoint; the separate 60-location population is not compared as if it were the global tabular test.")

elif page == "Findings & downloads":
    findings = ROOT / "docs/EXECUTIVE_FINDINGS.md"
    st.markdown(findings.read_text(encoding="utf-8"))
    st.subheader("Submission artifacts")
    for label, path, mime in [
        ("Research report (PDF)", ROOT / "reports/SkySense_Climate_Intelligence_Report.pdf", "application/pdf"),
        ("Research presentation (PPTX)", ROOT / "presentation/SkySense_Research_Presentation.pptx", "application/vnd.openxmlformats-officedocument.presentationml.presentation"),
        ("Measured model metrics (CSV)", ROOT / "reports/metrics/model_metrics.csv", "text/csv"),
    ]:
        if path.exists(): st.download_button(label, path.read_bytes(), file_name=path.name, mime=mime)
    st.subheader("Open research evidence")
    repo = "https://github.com/MDMinhajul-Islam/SkySense-Climate-Intelligence"
    links = st.columns(4)
    links[0].link_button("Executed notebooks", f"{repo}/tree/main/notebooks", width="stretch")
    links[1].link_button("GitHub source", repo, width="stretch")
    links[2].link_button("Scientific audit", f"{repo}/blob/main/docs/FINAL_SCIENTIFIC_AUDIT.md", width="stretch")
    links[3].link_button("Model evaluation", f"{repo}/blob/main/docs/MODEL_EVALUATION.md", width="stretch")
    st.caption("The report, presentation, and measured metrics download directly from this public deployment; supporting evidence opens in the public GitHub repository.")
    st.markdown("<div class='audit-note'>Use the report and presentation for assessed findings. The dashboard is an exploratory interface over the same generated artifacts.</div>", unsafe_allow_html=True)
