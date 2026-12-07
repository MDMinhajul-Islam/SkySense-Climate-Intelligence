"""Forecast metrics with robust edge-case handling."""
from __future__ import annotations

import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def regression_metrics(y_true, y_pred, mase_scale: float | None = None) -> dict[str, float]:
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    valid = np.isfinite(y_true) & np.isfinite(y_pred)
    y_true, y_pred = y_true[valid], y_pred[valid]
    if not len(y_true):
        return {k: float("nan") for k in ["mae", "rmse", "mse", "r2", "smape", "mase"]}
    mae = mean_absolute_error(y_true, y_pred)
    mse = mean_squared_error(y_true, y_pred)
    denom = np.abs(y_true) + np.abs(y_pred)
    smape = np.mean(np.divide(2 * np.abs(y_pred - y_true), denom, out=np.zeros_like(denom), where=denom > 0)) * 100
    return {
        "mae": float(mae), "rmse": float(np.sqrt(mse)), "mse": float(mse),
        "r2": float(r2_score(y_true, y_pred)) if len(y_true) > 1 else float("nan"),
        "smape": float(smape),
        "mase": float(mae / mase_scale) if mase_scale and mase_scale > 0 else float("nan"),
    }


def interval_metrics(y_true, lower, upper) -> dict[str, float]:
    y_true, lower, upper = map(lambda x: np.asarray(x, dtype=float), (y_true, lower, upper))
    valid = np.isfinite(y_true) & np.isfinite(lower) & np.isfinite(upper)
    if not valid.any():
        return {"interval_coverage": float("nan"), "interval_width": float("nan")}
    return {
        "interval_coverage": float(np.mean((y_true[valid] >= lower[valid]) & (y_true[valid] <= upper[valid]))),
        "interval_width": float(np.mean(upper[valid] - lower[valid])),
    }
