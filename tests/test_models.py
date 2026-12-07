from __future__ import annotations

import json

from skysense.features import build_features, make_split
from skysense.models import train_task


def test_small_forecast_training_and_precipitation_validity(daily_fixture, tmp_path):
    task, features = build_features(daily_fixture, "precip_mm", 1, [1, 2, 7], [3, 7])
    config = {"seed": 42, "max_train_rows": None, "random_forest_estimators": 8,
              "hist_gradient_iterations": 10, "permutation_rows": 20}
    split = make_split(daily_fixture.date, 15, 15)
    metrics, predictions, importance = train_task(task, features, "precip_mm", 1, split, config, tmp_path)
    assert not metrics.empty
    assert not importance.empty
    assert (predictions["validation_weighted_ensemble"] >= 0).all()
    assert (tmp_path / "precip_mm_h1_metadata.json").exists()
    metadata = json.loads((tmp_path / "precip_mm_h1_metadata.json").read_text())
    assert abs(sum(metadata["ensemble_weights"].values()) - 1) < 1e-12
    assert set(metadata["ensemble_models"]).issubset({"ridge", "hist_gradient_boosting", "random_forest"})
    assert (predictions["ensemble_lower_90"] <= predictions["validation_weighted_ensemble"]).all()
    assert (predictions["validation_weighted_ensemble"] <= predictions["ensemble_upper_90"]).all()
