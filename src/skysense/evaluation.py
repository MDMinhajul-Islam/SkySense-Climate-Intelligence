"""Forecast metrics with robust edge-case handling."""
from __future__ import annotations

import numpy as np
import pandas as pd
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


def selection_audit_tables(metrics: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Separate validation-selected performance from exploratory test minima."""
    comparable = metrics[metrics["partition"].isin(["validation", "test"])].copy()
    validation = comparable[comparable.partition.eq("validation")]
    selected_names = (validation.sort_values("rmse")
                      .groupby(["target", "horizon_days"], as_index=False).first()
                      [["target", "horizon_days", "model", "rmse"]]
                      .rename(columns={"rmse": "validation_rmse"}))
    selected_test = selected_names.merge(
        comparable[comparable.partition.eq("test")], on=["target", "horizon_days", "model"], how="left"
    )
    selected_test.insert(3, "selection_basis", "lowest validation RMSE")
    exploratory = (comparable[comparable.partition.eq("test")].sort_values("rmse")
                   .groupby(["target", "horizon_days"], as_index=False).first())
    exploratory.insert(3, "selection_basis", "exploratory lowest test RMSE; not used for selection")
    return selected_test, exploratory
