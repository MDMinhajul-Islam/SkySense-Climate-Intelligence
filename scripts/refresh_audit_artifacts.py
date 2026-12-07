"""Refresh non-model artifacts after the final scientific audit.

This deliberately does not retrain the verified global forecasting models.
Continent labels are not model features, so reviewed label corrections can be
propagated safely to descriptive artifacts and stored predictions.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from skysense.analysis import generate_analysis, generate_model_figures
from skysense.data import clean_data, load_raw, save_profile_artifacts
from skysense.deep_learning import run_lstm
from skysense.evaluation import selection_audit_tables


ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    raw_path = ROOT / "data/raw/GlobalWeatherRepository.csv"
    reports = ROOT / "reports"
    processed = ROOT / "data/processed"
    raw = load_raw(raw_path)
    daily, cleaning = clean_data(raw)
    daily.to_parquet(processed / "weather_daily_snapshots.parquet", index=False)
    save_profile_artifacts(raw, daily, raw_path, reports / "tables")
    (reports / "tables/cleaning_report.json").write_text(json.dumps(cleaning, indent=2), encoding="utf-8")

    locations = daily[["location_id", "continent"]].drop_duplicates("location_id")
    predictions = pd.read_parquet(processed / "test_predictions.parquet")
    predictions = predictions.drop(columns="continent").merge(locations, on="location_id", how="left")
    predictions.to_parquet(processed / "test_predictions.parquet", index=False)
    predictions.to_csv(reports / "metrics/test_predictions.csv", index=False)

    anomaly_path = processed / "anomaly_results.parquet"
    anomalies = pd.read_parquet(anomaly_path)
    anomalies = anomalies.drop(columns="continent").merge(locations, on="location_id", how="left")
    anomalies.to_parquet(anomaly_path, index=False)

    flagged_map = anomalies[anomalies["isolation_anomaly"]].copy()
    fig, ax = plt.subplots(figsize=(13, 6))
    scatter = ax.scatter(flagged_map.longitude, flagged_map.latitude, c=flagged_map.isolation_score,
                         cmap="viridis", s=18, alpha=.75, edgecolors="none")
    fig.colorbar(scatter, ax=ax, label="Isolation Forest score")
    ax.set(title=f"Isolation Forest Review Flags (n={len(flagged_map):,})", xlabel="Longitude", ylabel="Latitude",
           xlim=(-180, 180), ylim=(-90, 90))
    fig.tight_layout(); fig.savefig(reports / "figures/anomaly_review_map.png", dpi=180, facecolor="white"); plt.close(fig)

    generate_analysis(daily, reports)
    metrics = pd.read_csv(reports / "metrics/model_metrics.csv")
    selected, exploratory = selection_audit_tables(metrics)
    selected.to_csv(reports / "metrics/validation_selected_test_performance.csv", index=False)
    exploratory.to_csv(reports / "metrics/exploratory_best_test_models_by_task.csv", index=False)
    exploratory.to_csv(reports / "metrics/best_models_by_task.csv", index=False)
    importance = pd.read_csv(reports / "metrics/permutation_feature_importance.csv")
    generate_model_figures(metrics, predictions, importance, reports)
    shap = pd.read_csv(reports / "metrics/shap_feature_importance.csv")
    shap_value = next(name for name in ["mean_absolute_shap", "mean_abs_shap", "mean_absolute_shap_value"] if name in shap)
    shap_top = shap[(shap.target.eq("temperature_celsius")) & shap.horizon_days.eq(1)].nlargest(15, shap_value).sort_values(shap_value)
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.barh(shap_top.feature, shap_top[shap_value], color="#587a68")
    ax.set(title="One-Day Temperature SHAP Importance", xlabel="Mean absolute SHAP value (°C)", ylabel="Feature")
    fig.tight_layout(); fig.savefig(reports / "figures/shap_feature_importance.png", dpi=180, facecolor="white"); plt.close(fig)

    test = metrics[metrics.partition.eq("test")]
    ensemble = test[test.model.eq("validation_weighted_ensemble")]
    persistence_rows = test[test.model.eq("persistence")][["target","horizon_days","rmse","mae","n"]].rename(
        columns={"rmse":"persistence_rmse","mae":"persistence_mae","n":"persistence_n"})
    individual = (test[test.model.isin(["ridge","hist_gradient_boosting","random_forest"])].sort_values("rmse")
                  .groupby(["target","horizon_days"], as_index=False).first()
                  [["target","horizon_days","model","rmse","mae","n"]]
                  .rename(columns={"model":"best_individual","rmse":"best_individual_rmse","mae":"best_individual_mae","n":"best_individual_n"}))
    comparison = ensemble.merge(persistence_rows, on=["target","horizon_days"]).merge(individual, on=["target","horizon_days"])
    comparison["ensemble_rmse_improvement_vs_persistence_percent"] = 100 * (comparison.persistence_rmse - comparison.rmse) / comparison.persistence_rmse
    comparison["ensemble_rmse_improvement_vs_best_individual_percent"] = 100 * (comparison.best_individual_rmse - comparison.rmse) / comparison.best_individual_rmse
    comparison.to_csv(reports / "tables/ensemble_comparison.csv", index=False)

    config = json.loads((ROOT / "configs/fast.json").read_text(encoding="utf-8"))
    run_lstm(daily, config, reports, ROOT / "models")

    reviewer = reports / "reviewer"
    reviewer.mkdir(exist_ok=True)
    weather_columns = [
        "country", "location_name", "location_id", "continent", "date", "latitude", "longitude",
        "temperature_celsius", "precip_mm", "humidity", "wind_kph", "pressure_mb", "cloud",
        "visibility_km", "uv_index", "air_quality_PM2.5", "air_quality_PM10",
    ]
    sampled = daily.sort_values(["date", "location_id"]).iloc[::12][weather_columns]
    latest = daily[daily.date.eq(daily.date.max())][weather_columns]
    weather_sample = pd.concat([sampled, latest]).drop_duplicates(["location_id", "date"])
    weather_sample.to_csv(reviewer / "weather_sample.csv.gz", index=False, compression="gzip")

    flagged = anomalies[anomalies["isolation_anomaly"] | anomalies["anomaly_review_label"].eq("multimethod_review")]
    background = anomalies[~anomalies.index.isin(flagged.index)].iloc[::25].head(3000)
    anomaly_sample = pd.concat([flagged, background]).drop_duplicates()
    anomaly_sample.to_csv(reviewer / "anomaly_sample.csv.gz", index=False, compression="gzip")
    manifest = {
        "mode": "lightweight reviewer artifacts",
        "weather_rows": len(weather_sample),
        "anomaly_rows": len(anomaly_sample),
        "full_daily_rows": len(daily),
        "sampling": "every 12th sorted daily row plus all latest-date rows; anomaly flags plus deterministic background",
        "not_for_metric_recalculation": True,
    }
    (reviewer / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps({"cleaning": cleaning, "reviewer": manifest}, indent=2))


if __name__ == "__main__":
    main()
