from __future__ import annotations

import pytest
from fastapi import HTTPException

import api.main as api_main
from api.main import forecast, health, locations, metadata


def test_api_health_and_metadata():
    assert health() == {"status": "ok", "artifacts_available": True}
    payload = metadata()
    assert payload["live_forecast"] is False
    assert payload["targets"] == ["precip_mm", "temperature_celsius"]
    assert payload["horizons"] == [1, 3, 7]
    assert payload["locations"] > 100


def test_api_forecast_contract():
    location = locations()[0]
    response = forecast(location["location_id"], "temperature_celsius", 1)
    assert response.lower_90 <= response.prediction <= response.upper_90
    assert response.semantics == "retrospective held-out daily API-snapshot forecast"

    with pytest.raises(HTTPException) as error:
        forecast("not-a-location", "temperature_celsius", 1)
    assert error.value.status_code == 404


def test_api_uses_tracked_csv_without_local_parquet(monkeypatch):
    csv_path = api_main.ROOT / "reports/metrics/test_predictions.csv"
    monkeypatch.setattr(api_main, "prediction_artifact", lambda: csv_path)
    api_main.predictions.cache_clear()
    try:
        frame = api_main.predictions()
        assert set(frame["target"]) == {"temperature_celsius", "precip_mm"}
        assert len(frame) > 10_000
    finally:
        api_main.predictions.cache_clear()
