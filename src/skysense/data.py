"""Dataset profiling, validation, cleaning, and calendar alignment."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import country_converter as coco
import numpy as np
import pandas as pd

RAW_COLUMNS = [
    "country", "location_name", "latitude", "longitude", "timezone",
    "last_updated_epoch", "last_updated", "temperature_celsius",
    "temperature_fahrenheit", "condition_text", "wind_mph", "wind_kph",
    "wind_degree", "wind_direction", "pressure_mb", "pressure_in",
    "precip_mm", "precip_in", "humidity", "cloud", "feels_like_celsius",
    "feels_like_fahrenheit", "visibility_km", "visibility_miles", "uv_index",
    "gust_mph", "gust_kph", "air_quality_Carbon_Monoxide",
    "air_quality_Ozone", "air_quality_Nitrogen_dioxide",
    "air_quality_Sulphur_dioxide", "air_quality_PM2.5", "air_quality_PM10",
    "air_quality_us-epa-index", "air_quality_gb-defra-index", "sunrise",
    "sunset", "moonrise", "moonset", "moon_phase", "moon_illumination",
]

PHYSICAL_RANGES: dict[str, tuple[float, float]] = {
    "latitude": (-90, 90), "longitude": (-180, 180),
    "temperature_celsius": (-95, 65), "wind_kph": (0, 450),
    "gust_kph": (0, 500), "pressure_mb": (850, 1100),
    "precip_mm": (0, 2000), "humidity": (0, 100), "cloud": (0, 100),
    "visibility_km": (0, 1000), "uv_index": (0, 30),
    "moon_illumination": (0, 100), "air_quality_Carbon_Monoxide": (0, 100000),
    "air_quality_Ozone": (0, 5000), "air_quality_Nitrogen_dioxide": (0, 5000),
    "air_quality_Sulphur_dioxide": (0, 5000), "air_quality_PM2.5": (0, 10000),
    "air_quality_PM10": (0, 10000),
}

KNOWN_SNAPSHOTS = {
    "be39946635a451996421eaaacfba0d0b5727c6a599f3a57566f79ec2ac8ecb56": {
        "kaggle_version": 1106,
        "kaggle_last_updated_utc": "2026-10-13T05:48:05.777Z",
        "source_bytes": 45066643,
    }
}

# Reviewed translations and legacy spellings unresolved by country_converter.
# Turkey follows the UN M49 placement in Western Asia; suspect source city/country
# pairings remain documented rather than silently corrected.
CONTINENT_ALIASES = {
    "Kyrghyzstan": "Asia", "Bélgica": "Europe", "Estonie": "Europe",
    "Inde": "Asia", "Jemen": "Asia", "Komoren": "Africa",
    "Letonia": "Europe", "Malásia": "Asia", "Marrocos": "Africa",
    "Polônia": "Europe", "Saudi Arabien": "Asia", "Südkorea": "Asia",
    "Turkménistan": "Asia", "Гватемала": "America", "Польша": "Europe",
    "Турция": "Asia", "كولومبيا": "America", "火鸡": "Asia",
}


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_raw(path: str | Path) -> pd.DataFrame:
    path = Path(path)
    if not path.exists() or path.stat().st_size < 1_000_000:
        raise FileNotFoundError(f"Valid raw dataset not found at {path}")
    frame = pd.read_csv(path, low_memory=False)
    missing = sorted(set(RAW_COLUMNS) - set(frame.columns))
    if missing:
        raise ValueError(f"Raw dataset is missing required columns: {missing}")
    return frame


def profile_dataset(frame: pd.DataFrame, source: Path) -> dict[str, Any]:
    timestamp = pd.to_datetime(frame["last_updated"], errors="coerce")
    locations = frame[["country", "location_name", "latitude", "longitude"]].drop_duplicates()
    memory = int(frame.memory_usage(deep=True).sum())
    checksum = file_sha256(source)
    known = KNOWN_SNAPSHOTS.get(checksum, {})
    return {
        "dataset_id": "nelgiriyewithana/global-weather-repository",
        "source_file": source.name,
        "source_bytes": source.stat().st_size,
        "sha256": checksum,
        "kaggle_version": known.get("kaggle_version"),
        "kaggle_last_updated_utc": known.get("kaggle_last_updated_utc"),
        "snapshot_identity": "checksum-pinned" if known else "unrecognized-current-download",
        "observations": int(len(frame)),
        "features": int(frame.shape[1]),
        "columns": frame.columns.tolist(),
        "dtypes": {k: str(v) for k, v in frame.dtypes.items()},
        "missing_counts": {k: int(v) for k, v in frame.isna().sum().items()},
        "missing_percent": {k: float(v) for k, v in (frame.isna().mean() * 100).items()},
        "exact_duplicate_rows": int(frame.duplicated().sum()),
        "unique_countries": int(frame["country"].nunique(dropna=True)),
        "unique_city_labels": int(frame["location_name"].nunique(dropna=True)),
        "unique_locations": int(len(locations)),
        "earliest_timestamp": timestamp.min().isoformat(),
        "latest_timestamp": timestamp.max().isoformat(),
        "invalid_timestamps": int(timestamp.isna().sum()),
        "memory_bytes": memory,
        "timestamp_semantics": (
            "last_updated is the weather API record/update timestamp required by the assessment; "
            "it is not documented as a daily mean, minimum, maximum, or accumulation boundary"
        ),
    }


def clean_data(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    frame = raw.copy()
    before = {"rows": int(len(frame)), "literal_missing": int(frame.isna().sum().sum())}
    frame["timestamp"] = pd.to_datetime(frame["last_updated"], errors="coerce")
    frame["epoch_timestamp"] = pd.to_datetime(frame["last_updated_epoch"], unit="s", errors="coerce")
    frame["timestamp_epoch_delta_minutes"] = (
        (frame["timestamp"] - frame["epoch_timestamp"]).dt.total_seconds().abs() / 60
    )
    invalid_timestamp = int(frame["timestamp"].isna().sum())
    frame = frame.dropna(subset=["timestamp", "country", "location_name"])
    frame = frame.drop_duplicates()
    range_violations: dict[str, int] = {}
    for column, (low, high) in PHYSICAL_RANGES.items():
        values = pd.to_numeric(frame[column], errors="coerce")
        invalid = ~values.between(low, high) | ~np.isfinite(values)
        range_violations[column] = int(invalid.sum())
        frame.loc[invalid, column] = np.nan

    frame["country"] = frame["country"].astype(str).str.strip()
    frame["location_name"] = frame["location_name"].astype(str).str.strip()
    frame["location_id"] = (
        frame["country"] + "|" + frame["location_name"] + "|" +
        frame["latitude"].round(4).astype(str) + "|" + frame["longitude"].round(4).astype(str)
    )
    frame["date"] = frame["timestamp"].dt.normalize()
    # A location may have multiple update records on a calendar date. Keep the last
    # update as a daily snapshot; do not relabel it as a daily mean or total.
    duplicate_location_dates = int(frame.duplicated(["location_id", "date"], keep=False).sum())
    frame = (frame.sort_values(["location_id", "date", "timestamp"])
             .drop_duplicates(["location_id", "date"], keep="last"))

    # Convert unique labels once. The source occasionally includes translated or
    # mojibake country labels; those are retained and reported as unmapped.
    frame["continent"] = map_continents(frame["country"])
    frame["hemisphere"] = np.where(frame["latitude"] >= 0, "Northern", "Southern")
    numeric = frame.select_dtypes(include="number").columns
    infinite = int(np.isinf(frame[numeric].to_numpy(dtype=float, na_value=np.nan)).sum())
    frame[numeric] = frame[numeric].replace([np.inf, -np.inf], np.nan)
    frame = frame.sort_values(["date", "location_id"]).reset_index(drop=True)

    report = {
        "before": before,
        "after_rows": int(len(frame)),
        "rows_removed": int(before["rows"] - len(frame)),
        "invalid_timestamps_removed": invalid_timestamp,
        "duplicate_location_date_rows_reviewed": duplicate_location_dates,
        "physical_range_violations_set_missing": range_violations,
        "remaining_missing": {k: int(v) for k, v in frame.isna().sum().items() if v},
        "infinite_values_replaced": infinite,
        "unmapped_continent_rows": int((frame["continent"] == "Unmapped").sum()),
        "daily_semantics": "latest API snapshot per location and calendar date",
    }
    return frame, report


def map_continents(countries: pd.Series) -> pd.Series:
    """Map country labels transparently, including reviewed translations."""
    unique_countries = countries.drop_duplicates().tolist()
    unresolved = [name for name in unique_countries if name not in CONTINENT_ALIASES]
    converted = coco.convert(names=unresolved, to="continent", not_found="Unmapped")
    continent_map = dict(zip(unresolved, converted)) | CONTINENT_ALIASES
    mapped = countries.map(continent_map).astype("object")
    # country_converter may truncate a custom not-found marker to "U" when it
    # returns a fixed-width NumPy string array. Normalize all such sentinels.
    return mapped.mask(mapped.isin(["U", "not found", ""]), "Unmapped").fillna("Unmapped")


def save_profile_artifacts(raw: pd.DataFrame, clean: pd.DataFrame, source: Path, report_dir: Path) -> None:
    report_dir.mkdir(parents=True, exist_ok=True)
    profile = profile_dataset(raw, source)
    (report_dir / "dataset_profile.json").write_text(json.dumps(profile, indent=2), encoding="utf-8")
    pd.DataFrame({
        "column": raw.columns,
        "dtype": raw.dtypes.astype(str).values,
        "missing_count": raw.isna().sum().values,
        "missing_percent": (raw.isna().mean() * 100).values,
        "unique_values": [raw[c].nunique(dropna=True) for c in raw.columns],
    }).to_csv(report_dir / "dataset_summary.csv", index=False)
    coverage = (clean.groupby(["country", "location_name", "location_id"], as_index=False)
                .agg(first_date=("date", "min"), last_date=("date", "max"),
                     observations=("date", "size"), latitude=("latitude", "first"),
                     longitude=("longitude", "first"), continent=("continent", "first")))
    coverage["calendar_days"] = (coverage["last_date"] - coverage["first_date"]).dt.days + 1
    coverage["coverage_percent"] = 100 * coverage["observations"] / coverage["calendar_days"]
    coverage.to_csv(report_dir / "location_coverage.csv", index=False)

