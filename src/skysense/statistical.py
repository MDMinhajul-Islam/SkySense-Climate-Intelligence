"""Representative-location statistical forecasting experiments."""
from __future__ import annotations

import time

import numpy as np
import pandas as pd
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.holtwinters import ExponentialSmoothing

from .evaluation import regression_metrics
from .features import TemporalSplit


def statistical_benchmark(daily: pd.DataFrame, split: TemporalSplit) -> tuple[pd.DataFrame, pd.DataFrame]:
    counts = daily.groupby("location_id").size().sort_values(ascending=False)
    location_id = counts.index[0]
    location = daily[daily.location_id == location_id].sort_values("date")
    series = location.set_index("date")["temperature_celsius"].asfreq("D").ffill(limit=2).dropna()
    train = series[series.index < split.validation_start]
    test = series[series.index >= split.test_start]
    history = series[series.index < split.test_start]
    rows, preds = [], []
    scale = float(np.mean(np.abs(np.diff(train))))
    models = {
        "exponential_smoothing_7d": lambda: ExponentialSmoothing(history, trend="add", seasonal="add", seasonal_periods=7).fit(optimized=True),
        "arima_2_1_2": lambda: ARIMA(history, order=(2, 1, 2)).fit(),
    }
    for name, factory in models.items():
        started = time.perf_counter()
        try:
            fit = factory()
            forecast = np.asarray(fit.forecast(len(test)))
            elapsed = time.perf_counter() - started
            row = {"target": "temperature_celsius", "horizon_days": 1, "model": name,
                   "partition": "representative_location_test", "location_id": location_id,
                   "n": len(test), "train_seconds": elapsed, "status": "ok"}
            row.update(regression_metrics(test.to_numpy(), forecast, scale))
            rows.append(row)
            preds.extend({"location_id": location_id, "date": d, "target_value": y, "prediction": p, "model": name}
                         for d, y, p in zip(test.index, test.to_numpy(), forecast))
        except Exception as exc:  # convergence issues are reportable results
            rows.append({"target": "temperature_celsius", "horizon_days": 1, "model": name,
                         "partition": "representative_location_test", "location_id": location_id,
                         "n": len(test), "status": f"failed: {type(exc).__name__}: {exc}"})
    return pd.DataFrame(rows), pd.DataFrame(preds)
