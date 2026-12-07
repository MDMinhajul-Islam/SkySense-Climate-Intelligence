from __future__ import annotations

from pathlib import Path

import nbformat
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]


def test_research_artifacts_are_internally_consistent():
    metrics = pd.read_csv(ROOT / "reports/metrics/model_metrics.csv")
    # This tracked CSV is the reviewer/CI contract; local Parquet is optional.
    predictions = pd.read_csv(ROOT / "reports/metrics/test_predictions.csv")

    assert len(metrics) == 74
    assert set(metrics["horizon_days"]) == {1, 3, 7}
    assert set(predictions["target"]) == {"temperature_celsius", "precip_mm"}
    assert (predictions["ensemble_lower_90"] <= predictions["ensemble_upper_90"]).all()
    precip = predictions[predictions["target"] == "precip_mm"]
    assert (precip["validation_weighted_ensemble"] >= 0).all()


def test_all_notebooks_are_executed():
    paths = sorted((ROOT / "notebooks").glob("*.ipynb"))
    assert len(paths) == 14
    for path in paths:
        notebook = nbformat.read(path, as_version=4)
        code_cells = [cell for cell in notebook.cells if cell.cell_type == "code"]
        assert code_cells, path.name
        assert all(cell.execution_count is not None for cell in code_cells), path.name


def test_final_report_and_presentation_exist():
    report = ROOT / "reports/SkySense_Climate_Intelligence_Report.pdf"
    deck = ROOT / "presentation/SkySense_Research_Presentation.pptx"
    assert report.stat().st_size > 500_000
    assert deck.stat().st_size > 500_000


def test_unit_specific_benchmark_figures_replace_mixed_target_chart():
    figures = ROOT / "reports/figures"
    assert (figures / "temperature_rmse_by_horizon.png").exists()
    assert (figures / "precip_mm_rmse_by_horizon.png").exists()
    assert not (figures / "model_benchmark_rmse.png").exists()
