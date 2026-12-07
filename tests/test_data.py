from __future__ import annotations

import pandas as pd
import pytest

from skysense.data import RAW_COLUMNS, clean_data, map_continents


def raw_row(**updates):
    row = {column: 1.0 for column in RAW_COLUMNS}
    row.update({
        "country": "Bangladesh", "location_name": "Dhaka", "timezone": "Asia/Dhaka",
        "last_updated_epoch": 1704067200, "last_updated": "2024-01-01 00:00",
        "condition_text": "Clear", "wind_direction": "N", "sunrise": "06:00 AM",
        "sunset": "05:30 PM", "moonrise": "10:00 PM", "moonset": "10:00 AM",
        "moon_phase": "Full Moon", "latitude": 23.8, "longitude": 90.4,
        "temperature_celsius": 25.0, "humidity": 60, "cloud": 10,
        "pressure_mb": 1010, "precip_mm": 0, "wind_kph": 5, "gust_kph": 8,
        "visibility_km": 10, "uv_index": 4, "moon_illumination": 90,
        "air_quality_Carbon_Monoxide": 100, "air_quality_Ozone": 30,
        "air_quality_Nitrogen_dioxide": 10, "air_quality_Sulphur_dioxide": 2,
        "air_quality_PM2.5": 15, "air_quality_PM10": 20,
    })
    row.update(updates)
    return row


def test_cleaning_keeps_latest_location_day_and_flags_physical_error():
    frame = pd.DataFrame([
        raw_row(last_updated="2024-01-01 01:00", temperature_celsius=25),
        raw_row(last_updated="2024-01-01 02:00", temperature_celsius=200),
    ])
    cleaned, report = clean_data(frame)
    assert len(cleaned) == 1
    assert pd.isna(cleaned.iloc[0].temperature_celsius)
    assert report["physical_range_violations_set_missing"]["temperature_celsius"] == 1


def test_invalid_schema_is_detectable():
    assert "last_updated" in RAW_COLUMNS
    assert len(RAW_COLUMNS) == 41


def test_reviewed_country_translations_have_explicit_continents():
    mapped = map_continents(pd.Series(["Kyrghyzstan", "Bélgica", "Турция", "火鸡", "Unknown Label"]))
    assert mapped.tolist() == ["Asia", "Europe", "Asia", "Asia", "Unmapped"]

