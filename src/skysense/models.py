"""Chronological model training, validation-only selection, and ensembles."""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import Ridge
from sklearn.metrics import f1_score, precision_score, recall_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from .evaluation import interval_metrics, regression_metrics
from .features import TemporalSplit, split_masks


def _pipelines(seed: int, rf_estimators: int, hist_iterations: int) -> dict[str, Pipeline]:
    return {
        "ridge": Pipeline([
            ("imputer", SimpleImputer(strategy="median", add_indicator=True)),
            ("scale", StandardScaler()),
            ("model", Ridge(alpha=10.0)),
        ]),
        "hist_gradient_boosting": Pipeline([
            ("imputer", SimpleImputer(strategy="median", add_indicator=True)),
            ("model", HistGradientBoostingRegressor(
                max_iter=hist_iterations, learning_rate=0.06, max_leaf_nodes=31,
                l2_regularization=1.0, random_state=seed,
            )),
        ]),
        "random_forest": Pipeline([
            ("imputer", SimpleImputer(strategy="median", add_indicator=True)),
            ("model", RandomForestRegressor(
                n_estimators=rf_estimators, max_depth=18, min_samples_leaf=3,
                max_features=0.7, n_jobs=-1, random_state=seed,
            )),
        ]),
    }


def _metric_row(target: str, horizon: int, model: str, partition: str,
                y_true, y_pred, mase_scale: float, train_seconds: float = 0.0,
                inference_seconds: float = 0.0) -> dict[str, Any]:
    row: dict[str, Any] = {
        "target": target, "horizon_days": horizon, "model": model,
        "partition": partition, "n": int(np.isfinite(y_true).sum()),
        "train_seconds": train_seconds, "inference_seconds": inference_seconds,
    }
    row.update(regression_metrics(y_true, y_pred, mase_scale))
    if target == "precip_mm":
        actual = np.asarray(y_true) > 0
        predicted = np.asarray(y_pred) > 0.05
        row.update({
            "rain_precision": float(precision_score(actual, predicted, zero_division=0)),
            "rain_recall": float(recall_score(actual, predicted, zero_division=0)),
            "rain_f1": float(f1_score(actual, predicted, zero_division=0)),
        })
    return row


def train_task(
    frame: pd.DataFrame,
    feature_columns: list[str],
    target: str,
    horizon: int,
    split: TemporalSplit,
    config: dict[str, Any],
    model_dir: Path,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    train_mask, val_mask, test_mask = split_masks(frame, split)
    usable = frame["target_value"].notna()
    train, val, test = (frame.loc[m & usable].copy() for m in (train_mask, val_mask, test_mask))
    max_rows = config.get("max_train_rows")
    if max_rows and len(train) > max_rows:
        train = train.sort_values("date").tail(int(max_rows))
    if min(len(train), len(val), len(test)) == 0:
        raise ValueError(f"Empty temporal partition for {target} h={horizon}")
    X_train, y_train = train[feature_columns], train["target_value"]
    X_val, y_val = val[feature_columns], val["target_value"]
    X_test, y_test = test[feature_columns], test["target_value"]
    naive_scale = float(np.nanmean(np.abs(np.diff(y_train.to_numpy()))))
    rows: list[dict[str, Any]] = []
    predictions = test[["location_id", "country", "continent", "location_name", "date", "target_date", "target_value"]].copy()

    baseline_specs = {
        "persistence": (val["persistence_prediction"].to_numpy(), test["persistence_prediction"].to_numpy()),
        "rolling_mean_30d": (
            val.get(f"{target}_rolling_30_mean", val["persistence_prediction"]).to_numpy(),
            test.get(f"{target}_rolling_30_mean", test["persistence_prediction"]).to_numpy(),
        ),
    }
    val_predictions: dict[str, np.ndarray] = {}
    test_predictions: dict[str, np.ndarray] = {}
    for name, (pv, pt) in baseline_specs.items():
        if target == "precip_mm":
            pv, pt = np.clip(pv, 0, None), np.clip(pt, 0, None)
        val_predictions[name], test_predictions[name] = pv, pt
        rows.append(_metric_row(target, horizon, name, "validation", y_val, pv, naive_scale))
        rows.append(_metric_row(target, horizon, name, "test", y_test, pt, naive_scale))
        predictions[name] = pt

    fitted: dict[str, Pipeline] = {}
    timings: dict[str, tuple[float, float]] = {}
    for name, pipeline in _pipelines(config["seed"], config["random_forest_estimators"], config["hist_gradient_iterations"]).items():
        started = time.perf_counter()
        pipeline.fit(X_train, y_train)
        train_seconds = time.perf_counter() - started
        val_pred = pipeline.predict(X_val)
        started = time.perf_counter()
        test_pred = pipeline.predict(X_test)
        inference_seconds = time.perf_counter() - started
        if target == "precip_mm":
            val_pred, test_pred = np.clip(val_pred, 0, None), np.clip(test_pred, 0, None)
        fitted[name] = pipeline
        timings[name] = (train_seconds, inference_seconds)
        val_predictions[name], test_predictions[name] = val_pred, test_pred
        rows.append(_metric_row(target, horizon, name, "validation", y_val, val_pred, naive_scale, train_seconds, inference_seconds))
        rows.append(_metric_row(target, horizon, name, "test", y_test, test_pred, naive_scale, train_seconds, inference_seconds))
        predictions[name] = test_pred

    metrics = pd.DataFrame(rows)
    candidates = metrics[(metrics.partition == "validation") & metrics.model.isin(fitted)].sort_values("rmse")
    selected = candidates.head(min(3, len(candidates)))
    inverse = 1 / np.maximum(selected["rmse"].to_numpy(), 1e-9)
    weights = inverse / inverse.sum()
    names = selected["model"].tolist()
    ensemble_val = sum(w * val_predictions[n] for w, n in zip(weights, names))
    ensemble_test = sum(w * test_predictions[n] for w, n in zip(weights, names))
    if target == "precip_mm":
        ensemble_val, ensemble_test = np.clip(ensemble_val, 0, None), np.clip(ensemble_test, 0, None)
    rows.append(_metric_row(target, horizon, "validation_weighted_ensemble", "validation", y_val, ensemble_val, naive_scale))
    rows.append(_metric_row(target, horizon, "validation_weighted_ensemble", "test", y_test, ensemble_test, naive_scale))
    predictions["validation_weighted_ensemble"] = ensemble_test

    residual_quantile = float(np.quantile(np.abs(y_val.to_numpy() - ensemble_val), 0.90))
    predictions["ensemble_lower_90"] = ensemble_test - residual_quantile
    predictions["ensemble_upper_90"] = ensemble_test + residual_quantile
    if target == "precip_mm":
        predictions["ensemble_lower_90"] = predictions["ensemble_lower_90"].clip(lower=0)
    interval = interval_metrics(y_test, predictions["ensemble_lower_90"], predictions["ensemble_upper_90"])
    rows[-1].update(interval)
    metrics = pd.DataFrame(rows)

    best_name = selected.iloc[0]["model"]
    artifact_name = f"{target}_h{horizon}_{best_name}.joblib"
    model_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(fitted[best_name], model_dir / artifact_name)
    metadata = {
        "target": target, "horizon_days": horizon, "best_model": best_name,
        "artifact": artifact_name, "features": feature_columns,
        "validation_start": split.validation_start.isoformat(),
        "test_start": split.test_start.isoformat(), "test_end": split.test_end.isoformat(),
        "ensemble_models": names, "ensemble_weights": dict(zip(names, map(float, weights))),
        "conformal_absolute_residual_q90": residual_quantile,
        "train_rows": len(train), "validation_rows": len(val), "test_rows": len(test),
        "prediction_semantics": "retrospective daily API-snapshot forecast",
    }
    (model_dir / f"{target}_h{horizon}_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    perm_n = min(config["permutation_rows"], len(val))
    perm_frame = val.tail(perm_n)
    perm = permutation_importance(
        fitted[best_name], perm_frame[feature_columns], perm_frame["target_value"],
        n_repeats=3, random_state=config["seed"], scoring="neg_mean_absolute_error", n_jobs=-1,
    )
    importance = pd.DataFrame({
        "feature": feature_columns,
        "permutation_importance_mean": perm.importances_mean,
        "permutation_importance_std": perm.importances_std,
    })
    importance.insert(0, "model", best_name)
    importance.insert(0, "horizon_days", horizon)
    importance.insert(0, "target", target)
    importance = importance.sort_values("permutation_importance_mean", ascending=False)
    return metrics, predictions, importance

