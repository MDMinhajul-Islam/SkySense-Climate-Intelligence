"""End-to-end executable research pipeline."""
from __future__ import annotations

import argparse
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from .analysis import generate_analysis, generate_model_figures
from .anomalies import detect_anomalies
from .data import clean_data, load_raw, profile_dataset, save_profile_artifacts
from .features import build_features, make_split
from .models import train_task
from .evaluation import selection_audit_tables
from .statistical import statistical_benchmark


def _write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, default=str), encoding="utf-8")


def run(config_path: Path) -> None:
    config = json.loads(config_path.read_text(encoding="utf-8"))
    np.random.seed(config["seed"])
    root = Path.cwd()
    raw_path = root / "data/raw/GlobalWeatherRepository.csv"
    processed = root / "data/processed"
    reports = root / "reports"
    metrics_dir = reports / "metrics"
    models_dir = root / "models"
    experiments = root / "experiments"
    for directory in (processed, reports, metrics_dir, models_dir, experiments, root / "data/external", root / "notebooks"):
        directory.mkdir(parents=True, exist_ok=True)

    raw = load_raw(raw_path)
    clean, cleaning_report = clean_data(raw)
    clean.to_parquet(processed / "weather_daily_snapshots.parquet", index=False)
    save_profile_artifacts(raw, clean, raw_path, reports / "tables")
    _write_json(reports / "tables/cleaning_report.json", cleaning_report)
    generate_analysis(clean, reports)

    anomalies, anomaly_summary = detect_anomalies(clean, config["seed"], config["anomaly_sample_rows"])
    anomalies.to_parquet(processed / "anomaly_results.parquet", index=False)
    anomaly_summary.to_csv(reports / "tables/anomaly_method_comparison.csv", index=False)

    split = make_split(clean["date"], config["validation_days"], config["test_days"])
    all_metrics, all_predictions, all_importance = [], [], []
    feature_manifest = {}
    for target in config["targets"]:
        for horizon in config["horizons"]:
            print(f"Training {target} horizon={horizon}d", flush=True)
            task, features = build_features(clean, target, horizon, config["lags"], config["rolling_windows"])
            metrics, predictions, importance = train_task(
                task, features, target, horizon, split, config, models_dir)
            predictions["target"] = target
            predictions["horizon_days"] = horizon
            all_metrics.append(metrics)
            all_predictions.append(predictions)
            all_importance.append(importance)
            feature_manifest[f"{target}_h{horizon}"] = features

    statistical_metrics, statistical_predictions = statistical_benchmark(clean, split)
    metrics = pd.concat([*all_metrics, statistical_metrics], ignore_index=True, sort=False)
    predictions = pd.concat(all_predictions, ignore_index=True, sort=False)
    importance = pd.concat(all_importance, ignore_index=True, sort=False)
    metrics.to_csv(metrics_dir / "model_metrics.csv", index=False)
    predictions.to_parquet(processed / "test_predictions.parquet", index=False)
    predictions.to_csv(metrics_dir / "test_predictions.csv", index=False)
    statistical_predictions.to_csv(metrics_dir / "statistical_predictions.csv", index=False)
    importance.to_csv(metrics_dir / "permutation_feature_importance.csv", index=False)
    generate_model_figures(metrics, predictions, importance, reports)

    selected, exploratory = selection_audit_tables(metrics)
    selected.to_csv(metrics_dir / "validation_selected_test_performance.csv", index=False)
    exploratory.to_csv(metrics_dir / "exploratory_best_test_models_by_task.csv", index=False)
    exploratory.to_csv(metrics_dir / "best_models_by_task.csv", index=False)  # backwards-compatible, explicitly labeled
    _write_json(experiments / "feature_manifest.json", feature_manifest)
    _write_json(experiments / "run_manifest.json", {
        "completed_at_utc": datetime.now(timezone.utc).isoformat(),
        "config": config, "config_path": str(config_path),
        "dataset": profile_dataset(raw, raw_path),
        "split": {"validation_start": split.validation_start, "test_start": split.test_start, "test_end": split.test_end},
        "software": {"python": sys.version, "platform": platform.platform(), "pandas": pd.__version__},
        "semantics": "Daily rows are latest API snapshots per location/date; precipitation is not asserted to be a daily total.",
    })
    print(f"Pipeline complete: {len(clean):,} cleaned daily snapshots, {len(metrics):,} metric rows")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=Path("configs/fast.json"))
    args = parser.parse_args()
    run(args.config)


if __name__ == "__main__":
    main()
