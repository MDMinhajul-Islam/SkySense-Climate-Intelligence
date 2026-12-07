"""Generate model-specific SHAP importance on validation data."""
from __future__ import annotations

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import shap

from skysense.data import clean_data, load_raw
from skysense.features import build_features, make_split, split_masks

config = json.loads(Path("configs/fast.json").read_text())
daily, _ = clean_data(load_raw(Path("data/raw/GlobalWeatherRepository.csv")))
rows = []
for target in config["targets"]:
    for horizon in config["horizons"]:
        metadata = json.loads(Path(f"models/{target}_h{horizon}_metadata.json").read_text())
        task, features = build_features(daily, target, horizon, config["lags"], config["rolling_windows"])
        split = make_split(daily.date, config["validation_days"], config["test_days"])
        _, val_mask, _ = split_masks(task, split)
        sample = task.loc[val_mask & task.target_value.notna()].tail(250)
        pipeline = joblib.load(Path("models") / metadata["artifact"])
        transformed = pipeline[:-1].transform(sample[features])
        names = pipeline[0].get_feature_names_out(features).tolist()
        estimator = pipeline[-1]
        background = transformed[: min(80, len(transformed))]
        explained = transformed[-min(150, len(transformed)):]
        if metadata["best_model"] == "ridge":
            explainer = shap.LinearExplainer(estimator, background)
        else:
            explainer = shap.TreeExplainer(estimator)
        values = explainer.shap_values(explained)
        means = np.abs(np.asarray(values)).mean(axis=0)
        rows.extend({"target": target, "horizon_days": horizon, "model": metadata["best_model"],
                     "feature": name, "mean_absolute_shap": float(value)} for name, value in zip(names, means))
pd.DataFrame(rows).sort_values(["target", "horizon_days", "mean_absolute_shap"], ascending=[True, True, False]).to_csv(
    "reports/metrics/shap_feature_importance.csv", index=False)
print(f"Wrote {len(rows)} SHAP importance rows")
