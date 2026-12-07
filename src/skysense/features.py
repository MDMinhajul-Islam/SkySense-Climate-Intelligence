"""Leakage-safe, location-aware forecasting features and temporal splits."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class TemporalSplit:
    validation_start: pd.Timestamp
    test_start: pd.Timestamp
    test_end: pd.Timestamp


def make_split(dates: pd.Series, validation_days: int, test_days: int) -> TemporalSplit:
    maximum = pd.Timestamp(dates.max()).normalize()
    test_start = maximum - pd.Timedelta(days=test_days - 1)
    validation_start = test_start - pd.Timedelta(days=validation_days)
    if validation_start <= pd.Timestamp(dates.min()).normalize():
        raise ValueError("Insufficient temporal coverage for requested validation/test windows")
    return TemporalSplit(validation_start, test_start, maximum)


def _calendar_shift(frame: pd.DataFrame, column: str, days: int) -> pd.Series:
    source = frame[["location_id", "date", column]].copy()
    source["date"] = source["date"] + pd.Timedelta(days=days)
    source = source.rename(columns={column: f"{column}_lag_{days}"})
    keyed = frame[["location_id", "date"]].merge(source, on=["location_id", "date"], how="left")
    return keyed[f"{column}_lag_{days}"]


def build_features(
    daily: pd.DataFrame,
    target: str,
    horizon: int,
    lags: list[int],
    rolling_windows: list[int],
) -> tuple[pd.DataFrame, list[str]]:
    frame = daily.sort_values(["location_id", "date"]).reset_index(drop=True).copy()
    feature_columns: list[str] = ["latitude", "longitude"]
    history_columns = [
        target, "temperature_celsius", "precip_mm", "humidity", "wind_kph",
        "pressure_mb", "cloud", "visibility_km", "uv_index",
        "air_quality_PM2.5", "air_quality_PM10",
    ]
    history_columns = list(dict.fromkeys(c for c in history_columns if c in frame))
    for column in history_columns:
        for lag in lags:
            name = f"{column}_lag_{lag}"
            frame[name] = _calendar_shift(frame, column, lag)
            feature_columns.append(name)

    # Roll only lagged observations: the current row is excluded by shift(1).
    indexed = frame.set_index("date")
    for window in rolling_windows:
        for column in [target, "temperature_celsius", "precip_mm"]:
            if column not in frame:
                continue
            group = indexed.groupby("location_id")[column]
            for stat in ("mean", "std"):
                name = f"{column}_rolling_{window}_{stat}"
                values = group.transform(lambda s, w=window, fn=stat: getattr(s.shift(1).rolling(f"{w}D", min_periods=max(2, w // 3)), fn)())
                frame[name] = values.to_numpy()
                feature_columns.append(name)

    day = frame["date"].dt.dayofyear
    frame["day_sin"] = np.sin(2 * np.pi * day / 365.25)
    frame["day_cos"] = np.cos(2 * np.pi * day / 365.25)
    frame["month_sin"] = np.sin(2 * np.pi * frame["date"].dt.month / 12)
    frame["month_cos"] = np.cos(2 * np.pi * frame["date"].dt.month / 12)
    feature_columns += ["day_sin", "day_cos", "month_sin", "month_cos"]
    future = frame[["location_id", "date", target]].copy()
    future["date"] = future["date"] - pd.Timedelta(days=horizon)
    future = future.rename(columns={target: "target_value"})
    frame = frame.merge(future, on=["location_id", "date"], how="left")
    frame["target_date"] = frame["date"] + pd.Timedelta(days=horizon)
    frame["persistence_prediction"] = frame[f"{target}_lag_1"]
    feature_columns = list(dict.fromkeys(feature_columns))
    keep = ["location_id", "country", "continent", "location_name", "date", "target_date",
            "target_value", "persistence_prediction"] + feature_columns
    return frame[keep], feature_columns


def split_masks(frame: pd.DataFrame, split: TemporalSplit) -> tuple[pd.Series, pd.Series, pd.Series]:
    # Partition by target date so each label belongs wholly to one period.
    train = frame["target_date"] < split.validation_start
    validation = frame["target_date"].between(split.validation_start, split.test_start, inclusive="left")
    test = frame["target_date"].between(split.test_start, split.test_end, inclusive="both")
    if frame.loc[train, "target_date"].max() >= frame.loc[validation, "target_date"].min():
        raise AssertionError("Training and validation labels overlap")
    if frame.loc[validation, "target_date"].max() >= frame.loc[test, "target_date"].min():
        raise AssertionError("Validation and test labels overlap")
    return train, validation, test

