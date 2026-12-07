from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[1]
app = FastAPI(title="SkySense Climate Intelligence API", version="1.0.0")


def prediction_artifact() -> Path | None:
    """Prefer full local Parquet, with the tracked reviewer CSV as fallback."""
    candidates = (
        ROOT / "data/processed/test_predictions.parquet",
        ROOT / "reports/metrics/test_predictions.csv",
    )
    return next((path for path in candidates if path.exists()), None)


@lru_cache
def predictions() -> pd.DataFrame:
    path = prediction_artifact()
    if path is None:
        raise RuntimeError(
            "Research artifacts are unavailable; restore reports/metrics/test_predictions.csv "
            "or run the pipeline to generate data/processed/test_predictions.parquet"
        )
    return pd.read_parquet(path) if path.suffix == ".parquet" else pd.read_csv(path)


class ForecastResponse(BaseModel):
    location_id: str
    location_name: str
    target: str
    horizon_days: int
    forecast_origin: str
    prediction_date: str
    prediction: float
    lower_90: float
    upper_90: float
    actual_heldout: float
    semantics: str = "retrospective held-out daily API-snapshot forecast"


@app.get("/health")
def health():
    return {"status": "ok", "artifacts_available": prediction_artifact() is not None}


@app.get("/metadata")
def metadata():
    frame = predictions()
    return {"targets": sorted(frame.target.unique()), "horizons": sorted(map(int, frame.horizon_days.unique())),
            "locations": int(frame.location_id.nunique()), "live_forecast": False}


@app.get("/locations")
def locations():
    return predictions()[["location_id", "location_name", "country"]].drop_duplicates().to_dict("records")


@app.get("/forecast", response_model=ForecastResponse)
def forecast(location_id: str, target: str, horizon_days: int):
    frame = predictions()
    match = frame[(frame.location_id == location_id) & (frame.target == target) & (frame.horizon_days == horizon_days)].sort_values("target_date")
    if match.empty:
        raise HTTPException(404, "Unsupported location, target, or horizon")
    row = match.iloc[-1]
    return ForecastResponse(location_id=row.location_id, location_name=row.location_name, target=target,
                            horizon_days=horizon_days, forecast_origin=str(pd.Timestamp(row.date).date()),
                            prediction_date=str(pd.Timestamp(row.target_date).date()),
                            prediction=float(row.validation_weighted_ensemble), lower_90=float(row.ensemble_lower_90),
                            upper_90=float(row.ensemble_upper_90), actual_heldout=float(row.target_value))

