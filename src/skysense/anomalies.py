"""Robust univariate and multivariate anomaly analyses."""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import RobustScaler


ANOMALY_COLUMNS = [
    "temperature_celsius", "precip_mm", "humidity", "wind_kph", "pressure_mb",
    "visibility_km", "air_quality_PM2.5", "air_quality_PM10",
]


def detect_anomalies(frame: pd.DataFrame, seed: int, sample_rows: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    work = frame.copy()
    work["month"] = work["date"].dt.month
    grouped = work.groupby(["location_id", "month"])
    method_flags: list[str] = []
    for column in ANOMALY_COLUMNS:
        median = grouped[column].transform("median")
        mad = grouped[column].transform(lambda s: np.median(np.abs(s - np.median(s))))
        robust_z = 0.6745 * (work[column] - median) / mad.replace(0, np.nan)
        name = f"{column}_seasonal_mad_anomaly"
        work[name] = robust_z.abs() > 4.5
        method_flags.append(name)

    sample = work if len(work) <= sample_rows else work.sample(sample_rows, random_state=seed)
    matrix = SimpleImputer(strategy="median").fit_transform(sample[ANOMALY_COLUMNS])
    matrix = RobustScaler().fit_transform(matrix)
    detector = IsolationForest(n_estimators=200, contamination=0.01, random_state=seed, n_jobs=-1)
    sample = sample.copy()
    sample["isolation_score"] = -detector.fit(matrix).score_samples(matrix)
    sample["isolation_anomaly"] = detector.predict(matrix) == -1
    sample["robust_anomaly_count"] = sample[method_flags].sum(axis=1)
    sample["anomaly_review_label"] = np.select(
        [sample["isolation_anomaly"] & (sample["robust_anomaly_count"] > 0), sample["isolation_anomaly"]],
        ["multimethod_review", "multivariate_review"], default="not_flagged",
    )
    summary = pd.DataFrame([
        {"method": "isolation_forest", "feature": "multivariate", "flagged": int(sample["isolation_anomaly"].sum()), "evaluated": len(sample)},
        *[
            {"method": "seasonal_location_MAD", "feature": c.replace("_seasonal_mad_anomaly", ""),
             "flagged": int(sample[c].sum()), "evaluated": int(sample[c].notna().sum())}
            for c in method_flags
        ],
    ])
    columns = ["country", "continent", "location_name", "location_id", "latitude", "longitude", "date", *ANOMALY_COLUMNS,
               "isolation_score", "isolation_anomaly", "robust_anomaly_count", "anomaly_review_label"]
    return sample[columns].sort_values("isolation_score", ascending=False), summary

