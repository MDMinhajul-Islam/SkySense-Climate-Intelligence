from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]


class ArtifactUnavailableError(FileNotFoundError):
    """Raised when neither full nor published reviewer artifacts are available."""


def load_artifacts(root: Path = ROOT) -> dict:
    full_weather = root / "data/processed/weather_daily_snapshots.parquet"
    full_predictions = root / "data/processed/test_predictions.parquet"
    full_anomalies = root / "data/processed/anomaly_results.parquet"
    reviewer_weather = root / "reports/reviewer/weather_sample.csv.gz"
    reviewer_anomalies = root / "reports/reviewer/anomaly_sample.csv.gz"
    published_predictions = root / "reports/metrics/test_predictions.csv"
    common = {
        "metrics": root / "reports/metrics/model_metrics.csv",
        "importance": root / "reports/metrics/permutation_feature_importance.csv",
        "shap": root / "reports/metrics/shap_feature_importance.csv",
        "coverage": root / "reports/tables/location_coverage.csv",
        "environment": root / "reports/tables/environmental_associations.csv",
        "deep_losses": root / "reports/metrics/deep_learning_losses.csv",
        "profile": root / "reports/tables/dataset_profile.json",
        "cleaning": root / "reports/tables/cleaning_report.json",
    }
    missing_common = [str(path.relative_to(root)) for path in common.values() if not path.exists()]
    if missing_common:
        raise ArtifactUnavailableError(
            "Published research artifacts are incomplete: " + ", ".join(missing_common)
            + ". Clone the full repository or regenerate them with the README pipeline commands."
        )
    full_mode = all(path.exists() for path in [full_weather, full_predictions, full_anomalies])
    if full_mode:
        weather = pd.read_parquet(full_weather)
        predictions = pd.read_parquet(full_predictions)
        anomalies = pd.read_parquet(full_anomalies)
        mode = "Full local research artifacts"
    elif all(path.exists() for path in [reviewer_weather, published_predictions, reviewer_anomalies]):
        weather = pd.read_csv(reviewer_weather, parse_dates=["date"])
        predictions = pd.read_csv(published_predictions, parse_dates=["date", "target_date"])
        anomalies = pd.read_csv(reviewer_anomalies, parse_dates=["date"])
        mode = "Published lightweight reviewer mode"
    else:
        raise ArtifactUnavailableError(
            "No usable artifact set was found. Run `python -m skysense.pipeline --config configs/fast.json` "
            "for full mode, or restore the tracked `reports/reviewer` and prediction artifacts."
        )
    for frame, column in [(weather, "date"), (predictions, "date"), (predictions, "target_date"), (anomalies, "date")]:
        frame[column] = pd.to_datetime(frame[column])
    return {
        "weather": weather,
        "predictions": predictions,
        "anomalies": anomalies,
        "mode": mode,
        **{key: pd.read_csv(path) for key, path in common.items() if key not in {"profile", "cleaning"}},
        "profile": json.loads(common["profile"].read_text(encoding="utf-8")),
        "cleaning": json.loads(common["cleaning"].read_text(encoding="utf-8")),
    }
