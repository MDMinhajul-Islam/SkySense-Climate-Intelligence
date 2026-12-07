from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
st.set_page_config(page_title="SkySense Climate Intelligence", page_icon="🌍", layout="wide")
st.markdown("""
<style>
:root {--sky:#2d7dd2;--ink:#172a3a;--warm:#ef8354;}
.stApp {background: linear-gradient(180deg,#f7fbff 0,#ffffff 40%);}
h1,h2,h3 {color:var(--ink)}
[data-testid="stMetric"] {background:white;border:1px solid #dce8f3;border-radius:12px;padding:14px;}
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_artifacts():
    required = {
        "weather": ROOT / "data/processed/weather_daily_snapshots.parquet",
        "predictions": ROOT / "data/processed/test_predictions.parquet",
        "anomalies": ROOT / "data/processed/anomaly_results.parquet",
        "metrics": ROOT / "reports/metrics/model_metrics.csv",
        "importance": ROOT / "reports/metrics/permutation_feature_importance.csv",
        "coverage": ROOT / "reports/tables/location_coverage.csv",
        "environment": ROOT / "reports/tables/environmental_associations.csv",
    }
    missing = [str(path) for path in required.values() if not path.exists()]
    if missing:
        raise FileNotFoundError("Run the research pipeline first. Missing: " + ", ".join(missing))
    return {
        "weather": pd.read_parquet(required["weather"]),
        "predictions": pd.read_parquet(required["predictions"]),
        "anomalies": pd.read_parquet(required["anomalies"]),
        "metrics": pd.read_csv(required["metrics"]),
        "importance": pd.read_csv(required["importance"]),
        "coverage": pd.read_csv(required["coverage"]),
        "environment": pd.read_csv(required["environment"]),
    }


st.title("SkySense Climate Intelligence")
st.caption("Global weather forecasting, environmental analytics, and explainable machine learning")
try:
    data = load_artifacts()
except FileNotFoundError as exc:
    st.error(str(exc)); st.stop()

weather = data["weather"]
metrics = data["metrics"]
predictions = data["predictions"]
tabs = st.tabs(["Overview", "Data Quality", "EDA", "Global Map", "Anomalies", "Climate",
                "Environment", "Forecasting", "Benchmark", "Explainability", "Findings", "About"])

with tabs[0]:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Daily snapshots", f"{len(weather):,}")
    c2.metric("Locations", f"{weather.location_id.nunique():,}")
    c3.metric("Countries / territories", f"{weather.country.nunique():,}")
    c4.metric("Date coverage", f"{weather.date.min():%Y-%m-%d} to {weather.date.max():%Y-%m-%d}")
    test = metrics[metrics.partition.eq("test")].sort_values("rmse")
    st.subheader("Best measured test result by task")
    st.dataframe(test.groupby(["target", "horizon_days"], as_index=False).first()[
        ["target", "horizon_days", "model", "n", "mae", "rmse", "r2", "mase"]], use_container_width=True)
    st.info("Daily records are latest API snapshots per location/date. Results do not represent official meteorological forecasts or long-term climate-change attribution.")

with tabs[1]:
    profile = json.loads((ROOT / "reports/tables/dataset_profile.json").read_text())
    cleaning = json.loads((ROOT / "reports/tables/cleaning_report.json").read_text())
    st.json({"raw_profile": profile, "cleaning": cleaning}, expanded=False)
    st.subheader("Observation coverage by location")
    st.dataframe(data["coverage"].sort_values("coverage_percent").head(100), use_container_width=True)

with tabs[2]:
    variable = st.selectbox("Variable", ["temperature_celsius", "precip_mm", "humidity", "wind_kph", "pressure_mb"], key="eda_var")
    continent = st.multiselect("Continent", sorted(weather.continent.unique()), default=sorted(weather.continent.unique()), key="eda_cont")
    subset = weather[weather.continent.isin(continent)]
    st.plotly_chart(px.histogram(subset, x=variable, color="continent", marginal="box", nbins=60,
                                 title=f"{variable.replace('_',' ').title()} distribution"), use_container_width=True)
    corr_vars = ["temperature_celsius", "precip_mm", "humidity", "wind_kph", "pressure_mb", "air_quality_PM2.5"]
    st.plotly_chart(px.imshow(subset[corr_vars].corr(method="spearman"), color_continuous_scale="RdBu_r", zmin=-1, zmax=1,
                              title="Spearman correlation (filtered observations)"), use_container_width=True)

with tabs[3]:
    map_variable = st.selectbox("Map layer", ["temperature_celsius", "precip_mm", "air_quality_PM2.5"], key="map_var")
    date = st.select_slider("Snapshot date", options=sorted(weather.date.unique()), value=weather.date.max())
    snap = weather[weather.date.eq(date)]
    fig = px.scatter_geo(snap, lat="latitude", lon="longitude", color=map_variable,
                         hover_name="location_name", hover_data=["country", map_variable],
                         projection="natural earth", title=f"Sampled-city {map_variable} on {pd.Timestamp(date):%Y-%m-%d}")
    st.plotly_chart(fig, use_container_width=True)

with tabs[4]:
    anomalies = data["anomalies"]
    method = st.selectbox("Review set", ["All scored", "Isolation Forest flags", "Multi-method flags"])
    if method == "Isolation Forest flags": anomalies = anomalies[anomalies.isolation_anomaly]
    if method == "Multi-method flags": anomalies = anomalies[anomalies.anomaly_review_label.eq("multimethod_review")]
    st.plotly_chart(px.scatter_geo(anomalies.head(10000), lat="latitude" if "latitude" in anomalies else None,
                                   lon="longitude" if "longitude" in anomalies else None,
                                   color="isolation_score", hover_name="location_name"), use_container_width=True) if "latitude" in anomalies else None
    st.dataframe(anomalies.head(500), use_container_width=True)
    st.caption("The 1% Isolation Forest review threshold and robust flags are unsupervised screening tools, not accuracy claims.")

with tabs[5]:
    monthly = weather.assign(month=weather.date.dt.month).groupby(["continent", "month"], as_index=False).agg(
        temperature_celsius=("temperature_celsius", "mean"), precip_mm=("precip_mm", "mean"), n=("date", "size"))
    st.plotly_chart(px.line(monthly, x="month", y="temperature_celsius", color="continent", markers=True,
                            title="Available-period monthly weather pattern"), use_container_width=True)
    st.caption("Coverage is about 29 months. The analysis describes weather variability and seasonal patterns, not a long-term climate trend.")

with tabs[6]:
    env = data["environment"]
    metric = st.radio("Association", ["spearman_pooled", "pearson_within_location_demeaned"], horizontal=True)
    pivot = env.pivot(index="weather_variable", columns="pollutant", values=metric)
    st.plotly_chart(px.imshow(pivot, color_continuous_scale="RdBu_r", zmin=-1, zmax=1,
                              title="Weather–pollutant associations"), use_container_width=True)
    st.caption("Observational associations do not establish causation. Within-location demeaning reduces, but does not eliminate, confounding.")

with tabs[7]:
    target = st.selectbox("Target", sorted(predictions.target.unique()), key="fc_target")
    horizon = st.selectbox("Horizon (days)", sorted(predictions[predictions.target.eq(target)].horizon_days.unique()), key="fc_h")
    choices = predictions[(predictions.target.eq(target)) & (predictions.horizon_days.eq(horizon))]
    location = st.selectbox("Supported location", sorted(choices.location_id.unique()), key="fc_loc")
    view = choices[choices.location_id.eq(location)].sort_values("target_date")
    plot = view.melt(id_vars="target_date", value_vars=["target_value", "validation_weighted_ensemble"], var_name="series", value_name="value")
    st.plotly_chart(px.line(plot, x="target_date", y="value", color="series", markers=True,
                            title="Held-out actual versus retrospective forecast"), use_container_width=True)
    st.dataframe(view.tail(10)[["location_name", "target_date", "target_value", "validation_weighted_ensemble", "ensemble_lower_90", "ensemble_upper_90"]])
    st.warning("This is retrospective evaluation anchored to the dataset timestamp, not a live forecast for today.")

with tabs[8]:
    test = metrics[metrics.partition.eq("test")]
    chosen = st.selectbox("Metric", ["mae", "rmse", "mase", "r2", "train_seconds"], key="metric")
    st.plotly_chart(px.bar(test, x="horizon_days", y=chosen, color="model", facet_col="target", barmode="group",
                           title=f"Test {chosen.upper()} by task"), use_container_width=True)
    st.dataframe(test.sort_values(["target", "horizon_days", "rmse"]), use_container_width=True)

with tabs[9]:
    importance = data["importance"]
    target = st.selectbox("Target", sorted(importance.target.unique()), key="imp_target")
    horizon = st.selectbox("Horizon", sorted(importance[importance.target.eq(target)].horizon_days.unique()), key="imp_h")
    top = importance[(importance.target.eq(target)) & (importance.horizon_days.eq(horizon))].nlargest(20, "permutation_importance_mean")
    st.plotly_chart(px.bar(top, y="feature", x="permutation_importance_mean", orientation="h",
                           error_x="permutation_importance_std", title="Validation permutation importance"), use_container_width=True)

with tabs[10]:
    st.markdown((ROOT / "docs/EXECUTIVE_FINDINGS.md").read_text(encoding="utf-8") if (ROOT / "docs/EXECUTIVE_FINDINGS.md").exists() else "Findings generate after the full pipeline.")

with tabs[11]:
    st.markdown("""
**Developer:** Md. Minhajul Islam  
**Assessment:** PM Accelerator Data Science technical assessment  
**Dataset:** Global Weather Repository by Nidula Elgiriyewithana on Kaggle  
**Scope:** Experimental research models for retrospective evaluation. They do not replace operational weather services.  
**License:** MIT for code; dataset terms remain separate.
""")

