from __future__ import annotations

import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def daily_fixture() -> pd.DataFrame:
    rows = []
    for location, country, lat, offset in [("A", "X", 10.0, 0.0), ("B", "Y", -20.0, 5.0)]:
        for i, date in enumerate(pd.date_range("2024-01-01", periods=80, freq="D")):
            if location == "B" and i == 10:
                continue
            rows.append({
                "location_id": location, "location_name": location, "country": country,
                "continent": "Test", "date": date, "latitude": lat, "longitude": lat + 1,
                "temperature_celsius": offset + 15 + np.sin(i / 10), "precip_mm": float(i % 8 == 0),
                "humidity": 50 + i % 10, "wind_kph": 10.0, "pressure_mb": 1010.0,
                "cloud": 20.0, "visibility_km": 10.0, "uv_index": 4.0,
                "air_quality_PM2.5": 8.0, "air_quality_PM10": 12.0,
            })
    return pd.DataFrame(rows)

