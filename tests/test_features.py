from __future__ import annotations

import pandas as pd

from skysense.features import build_features, make_split, split_masks


def test_calendar_lag_does_not_jump_missing_day(daily_fixture):
    task, _ = build_features(daily_fixture, "temperature_celsius", 1, [1, 7], [3])
    row = task[(task.location_id == "B") & (task.date == pd.Timestamp("2024-01-12"))].iloc[0]
    assert pd.isna(row["temperature_celsius_lag_1"])


def test_target_is_exact_calendar_horizon(daily_fixture):
    task, _ = build_features(daily_fixture, "temperature_celsius", 3, [1], [3])
    row = task[(task.location_id == "A") & (task.date == pd.Timestamp("2024-01-01"))].iloc[0]
    expected = daily_fixture[(daily_fixture.location_id == "A") & (daily_fixture.date == pd.Timestamp("2024-01-04"))].temperature_celsius.iloc[0]
    assert row.target_value == expected
    assert row.target_date == pd.Timestamp("2024-01-04")


def test_temporal_partitions_are_disjoint_by_target_date(daily_fixture):
    task, _ = build_features(daily_fixture, "temperature_celsius", 7, [1, 7], [3])
    split = make_split(daily_fixture.date, validation_days=15, test_days=15)
    train, validation, test = split_masks(task, split)
    assert task.loc[train, "target_date"].max() < task.loc[validation, "target_date"].min()
    assert task.loc[validation, "target_date"].max() < task.loc[test, "target_date"].min()

