from __future__ import annotations

import json

import pandas as pd
import pytest

from dashboard.data_access import ArtifactUnavailableError, load_artifacts


def _write_common(root):
    (root / "reports/metrics").mkdir(parents=True)
    (root / "reports/tables").mkdir(parents=True)
    pd.DataFrame({"target":["temperature_celsius"],"horizon_days":[1]}).to_csv(root / "reports/metrics/model_metrics.csv", index=False)
    pd.DataFrame({"target":["temperature_celsius"],"horizon_days":[1]}).to_csv(root / "reports/metrics/permutation_feature_importance.csv", index=False)
    pd.DataFrame({"target":["temperature_celsius"],"horizon_days":[1]}).to_csv(root / "reports/metrics/shap_feature_importance.csv", index=False)
    pd.DataFrame({"location_id":["x"]}).to_csv(root / "reports/tables/location_coverage.csv", index=False)
    pd.DataFrame({"weather_variable":["humidity"]}).to_csv(root / "reports/tables/environmental_associations.csv", index=False)
    pd.DataFrame({"epoch":[1]}).to_csv(root / "reports/metrics/deep_learning_losses.csv", index=False)
    (root / "reports/tables/dataset_profile.json").write_text(json.dumps({"observations": 1}))
    (root / "reports/tables/cleaning_report.json").write_text(json.dumps({"after_rows": 1}))


def test_dashboard_loads_published_reviewer_mode_without_parquet(tmp_path):
    _write_common(tmp_path)
    reviewer = tmp_path / "reports/reviewer"; reviewer.mkdir()
    weather = pd.DataFrame({"date":["2026-01-01"],"location_id":["x"]})
    weather.to_csv(reviewer / "weather_sample.csv.gz", index=False, compression="gzip")
    anomalies = pd.DataFrame({"date":["2026-01-01"],"location_id":["x"]})
    anomalies.to_csv(reviewer / "anomaly_sample.csv.gz", index=False, compression="gzip")
    pd.DataFrame({"date":["2025-12-31"],"target_date":["2026-01-01"]}).to_csv(tmp_path / "reports/metrics/test_predictions.csv", index=False)
    loaded = load_artifacts(tmp_path)
    assert loaded["mode"] == "Published lightweight reviewer mode"
    assert pd.api.types.is_datetime64_any_dtype(loaded["weather"]["date"])


def test_dashboard_missing_artifacts_message_is_actionable(tmp_path):
    with pytest.raises(ArtifactUnavailableError, match="Published research artifacts are incomplete"):
        load_artifacts(tmp_path)
