import numpy as np

from skysense.evaluation import interval_metrics, regression_metrics


def test_regression_metrics_support_negative_temperature():
    result = regression_metrics([-5, 0, 5], [-4, -1, 6], mase_scale=2)
    assert result["mae"] == 1
    assert result["mase"] == 0.5
    assert np.isfinite(result["smape"])


def test_interval_metrics():
    result = interval_metrics([0, 1, 2], [-1, 0, 3], [1, 2, 4])
    assert result["interval_coverage"] == 2 / 3

