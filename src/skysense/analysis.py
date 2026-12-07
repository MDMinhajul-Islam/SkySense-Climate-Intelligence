"""Measured EDA, climate, environmental, and geospatial artifacts."""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

WEATHER = ["temperature_celsius", "precip_mm", "humidity", "wind_kph", "pressure_mb", "visibility_km", "uv_index"]
AIR = ["air_quality_Carbon_Monoxide", "air_quality_Ozone", "air_quality_Nitrogen_dioxide",
       "air_quality_Sulphur_dioxide", "air_quality_PM2.5", "air_quality_PM10"]


def _save(fig: plt.Figure, path: Path) -> None:
    fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def generate_analysis(daily: pd.DataFrame, reports: Path) -> dict[str, pd.DataFrame]:
    figures = reports / "figures"
    tables = reports / "tables"
    figures.mkdir(parents=True, exist_ok=True)
    tables.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", context="notebook")

    descriptive = daily[WEATHER + AIR].describe(percentiles=[.01, .05, .25, .5, .75, .95, .99]).T
    descriptive.to_csv(tables / "descriptive_statistics.csv")
    monthly = (daily.assign(month=daily.date.dt.month)
               .groupby(["continent", "hemisphere", "month"], as_index=False)
               .agg(temperature_celsius=("temperature_celsius", "mean"),
                    precip_mm=("precip_mm", "mean"), humidity=("humidity", "mean"),
                    observations=("date", "size")))
    monthly.to_csv(tables / "seasonal_patterns.csv", index=False)
    geo = (daily.groupby(["country", "continent"], as_index=False)
           .agg(temperature_celsius=("temperature_celsius", "mean"),
                precip_mm=("precip_mm", "mean"), pm25=("air_quality_PM2.5", "median"),
                latitude=("latitude", "mean"), longitude=("longitude", "mean"),
                observations=("date", "size"), locations=("location_id", "nunique")))
    geo.to_csv(tables / "country_geospatial_summary.csv", index=False)

    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
    sns.histplot(daily["temperature_celsius"], bins=60, ax=axes[0], color="#ef8354")
    axes[0].set(title="Global Daily-Snapshot Temperature Distribution", xlabel="Temperature (°C)", ylabel="Observations")
    positive_precip = daily.loc[daily.precip_mm > 0, "precip_mm"]
    sns.histplot(np.log1p(positive_precip), bins=60, ax=axes[1], color="#2d7dd2")
    axes[1].set(title="Positive Precipitation Distribution", xlabel="log(1 + precipitation snapshot, mm)", ylabel="Observations")
    _save(fig, figures / "temperature_precipitation_distributions.png")

    corr = daily[WEATHER + AIR].corr(method="spearman")
    corr.to_csv(tables / "spearman_correlation_matrix.csv")
    fig, ax = plt.subplots(figsize=(12, 10))
    sns.heatmap(corr, cmap="vlag", center=0, vmin=-1, vmax=1, ax=ax, square=True, cbar_kws={"label": "Spearman ρ"})
    ax.set_title("Weather and Air-Quality Rank Correlations\n(global pooled observations; association, not causation)")
    _save(fig, figures / "correlation_heatmap.png")

    global_daily = daily.groupby("date", as_index=False).agg(
        temperature_celsius=("temperature_celsius", "mean"), precip_mm=("precip_mm", "mean"),
        observations=("location_id", "nunique"))
    fig, ax = plt.subplots(figsize=(13, 5))
    ax.plot(global_daily.date, global_daily.temperature_celsius, color="#d56745", linewidth=1.3, label="Available-location mean")
    ax.set(title="Available-Location Mean Temperature and Sampling Coverage", xlabel="Update date", ylabel="Temperature (°C)")
    coverage_ax = ax.twinx()
    coverage_ax.fill_between(global_daily.date, 0, global_daily.observations, color="#9eb8c7", alpha=.22, label="Reporting locations")
    coverage_ax.set_ylabel("Reporting locations")
    note = "Changes can reflect sampling composition; this is available-period weather variability, not a climate-change trend."
    ax.text(.01, .02, note, transform=ax.transAxes, fontsize=8)
    _save(fig, figures / "global_temperature_timeseries.png")

    fig, ax = plt.subplots(figsize=(13, 6))
    sns.lineplot(data=monthly, x="month", y="temperature_celsius", hue="continent", marker="o", ax=ax)
    ax.set(title="Monthly Temperature Pattern by Continent", xlabel="Calendar month", ylabel="Mean snapshot temperature (°C)")
    _save(fig, figures / "continent_seasonality.png")

    latest_date = daily.date.max()
    latest = daily[daily.date == latest_date]
    fig, ax = plt.subplots(figsize=(13, 6))
    scatter = ax.scatter(latest.longitude, latest.latitude, c=latest.temperature_celsius,
                         cmap="coolwarm", s=25, alpha=.8, edgecolors="none")
    fig.colorbar(scatter, ax=ax, label="Temperature (°C)")
    ax.set(title=f"Global Temperature Snapshots — {latest_date.date()} (sampled cities)",
           xlabel="Longitude", ylabel="Latitude", xlim=(-180, 180), ylim=(-90, 90))
    _save(fig, figures / "global_temperature_map.png")

    fig, ax = plt.subplots(figsize=(13, 6))
    air_scatter = ax.scatter(latest.longitude, latest.latitude, c=latest["air_quality_PM2.5"],
                             cmap="magma_r", s=25, alpha=.8, edgecolors="none")
    fig.colorbar(air_scatter, ax=ax, label="PM2.5 (source units)")
    ax.set(title=f"Global PM2.5 Snapshots — {latest_date.date()} (sampled cities)",
           xlabel="Longitude", ylabel="Latitude", xlim=(-180, 180), ylim=(-90, 90))
    _save(fig, figures / "global_pm25_map.png")

    # Pooled and within-location (demeaned) pollutant-weather associations.
    assoc_rows = []
    demeaned = daily[WEATHER + AIR].copy()
    demeaned[WEATHER + AIR] = daily.groupby("location_id")[WEATHER + AIR].transform(lambda s: s - s.mean())
    for weather in WEATHER:
        for pollutant in AIR:
            pair = daily[[weather, pollutant]].dropna()
            within = demeaned[[weather, pollutant]].dropna()
            assoc_rows.append({
                "weather_variable": weather, "pollutant": pollutant, "n": len(pair),
                "pearson_pooled": pair[weather].corr(pair[pollutant], method="pearson"),
                "spearman_pooled": pair[weather].corr(pair[pollutant], method="spearman"),
                "pearson_within_location_demeaned": within[weather].corr(within[pollutant], method="pearson"),
            })
    associations = pd.DataFrame(assoc_rows)
    associations.to_csv(tables / "environmental_associations.csv", index=False)

    latitude_bands = pd.cut(daily.latitude, [-90, -60, -30, 0, 30, 60, 90], include_lowest=True)
    lat_summary = (daily.assign(latitude_band=latitude_bands.astype(str))
                   .groupby("latitude_band", as_index=False, observed=True)
                   .agg(temperature_celsius=("temperature_celsius", "mean"),
                        temperature_std=("temperature_celsius", "std"),
                        precip_mm=("precip_mm", "mean"), observations=("date", "size")))
    lat_summary.to_csv(tables / "latitude_patterns.csv", index=False)
    return {"descriptive": descriptive, "monthly": monthly, "geo": geo,
            "environmental": associations, "latitude": lat_summary, "global_daily": global_daily}


def generate_model_figures(metrics: pd.DataFrame, predictions: pd.DataFrame, importance: pd.DataFrame, reports: Path) -> None:
    figures = reports / "figures"
    test = metrics[(metrics.partition == "test") & metrics.model.isin([
        "persistence", "ridge", "hist_gradient_boosting", "random_forest", "validation_weighted_ensemble"])]
    labels = {
        "persistence": "Persistence", "ridge": "Ridge",
        "hist_gradient_boosting": "HistGradientBoosting",
        "random_forest": "Random forest",
        "validation_weighted_ensemble": "Validation-weighted ensemble",
    }
    for target, target_label, unit in [
        ("temperature_celsius", "Temperature", "°C"),
        ("precip_mm", "Precipitation snapshot", "mm"),
    ]:
        target_metrics = test[test.target.eq(target)].copy()
        target_metrics["model_label"] = target_metrics.model.map(labels)
        for metric, metric_label in [("rmse", "RMSE"), ("mae", "MAE")]:
            fig, ax = plt.subplots(figsize=(13, 6))
            sns.lineplot(data=target_metrics, x="horizon_days", y=metric, hue="model_label",
                         marker="o", linewidth=2, errorbar=None, ax=ax, palette="colorblind")
            counts = target_metrics.groupby("horizon_days")["n"].max().astype(int)
            count_note = "; ".join(f"h={h}: n={n:,}" for h, n in counts.items())
            ax.set(title=f"Leakage-Free Test {target_label} {metric_label} by Forecast Horizon",
                   xlabel="Forecast horizon (calendar days)", ylabel=f"{metric_label} ({unit})",
                   xticks=sorted(target_metrics.horizon_days.unique()))
            ax.text(.01, -.19, count_note + ". Same target-specific test rows across models.",
                    transform=ax.transAxes, fontsize=9)
            ax.legend(title="Model", frameon=False, bbox_to_anchor=(1.01, 1), loc="upper left")
            filename = f"{target.replace('_celsius', '')}_{metric}_by_horizon.png"
            _save(fig, figures / filename)
    temp = predictions[(predictions.target == "temperature_celsius") & (predictions.horizon_days == 1)].copy()
    if not temp.empty:
        location = temp.location_id.value_counts().index[0]
        temp = temp[temp.location_id == location].sort_values("target_date")
        fig, ax = plt.subplots(figsize=(13, 5))
        ax.plot(temp.target_date, temp.target_value, label="Observed", color="#172a3a")
        ax.plot(temp.target_date, temp.validation_weighted_ensemble, label="Ensemble", color="#ef8354")
        ax.fill_between(temp.target_date, temp.ensemble_lower_90, temp.ensemble_upper_90, color="#ef8354", alpha=.2, label="90% conformal interval")
        ax.set(title=f"Held-Out One-Day Temperature Forecast — {temp.location_name.iloc[0]}", xlabel="Target date", ylabel="Temperature (°C)")
        ax.legend()
        _save(fig, figures / "heldout_temperature_forecast.png")
    top = importance[(importance.target == "temperature_celsius") & (importance.horizon_days == 1)].head(15)
    if not top.empty:
        fig, ax = plt.subplots(figsize=(10, 7))
        sns.barplot(data=top, y="feature", x="permutation_importance_mean", color="#2d7dd2", ax=ax)
        ax.set(title="Temperature Feature Importance (validation permutation)", xlabel="Increase in MAE when permuted", ylabel="Feature")
        _save(fig, figures / "feature_importance.png")

