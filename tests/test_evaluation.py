import numpy as np
import pandas as pd

from skysense.evaluation import interval_metrics, regression_metrics, selection_audit_tables


def test_regression_metrics_support_negative_temperature():
    result = regression_metrics([-5, 0, 5], [-4, -1, 6], mase_scale=2)
    assert result["mae"] == 1
    assert result["mase"] == 0.5
    assert np.isfinite(result["smape"])


def test_interval_metrics():
    result = interval_metrics([0, 1, 2], [-1, 0, 3], [1, 2, 4])
    assert result["interval_coverage"] == 2 / 3


def test_validation_selection_is_not_replaced_by_test_minimum():
    metrics = pd.DataFrame([
        {"target":"t","horizon_days":1,"model":"a","partition":"validation","rmse":1.0},
        {"target":"t","horizon_days":1,"model":"b","partition":"validation","rmse":2.0},
        {"target":"t","horizon_days":1,"model":"a","partition":"test","rmse":3.0},
        {"target":"t","horizon_days":1,"model":"b","partition":"test","rmse":1.5},
    ])
    selected, exploratory = selection_audit_tables(metrics)
    assert selected.iloc[0].model == "a"
    assert exploratory.iloc[0].model == "b"

