# Final submission

Submission date: 8 December 2026.

## Primary artifacts

- `reports/SkySense_Climate_Intelligence_Report.pdf` — 14-page final research report.
- `presentation/SkySense_Research_Presentation.pptx` — 20-slide editable presentation.
- `dashboard/app.py` — ten-workflow interactive research workspace.
- `notebooks/` — 14 executed notebooks.
- `reports/reviewer/` — tracked lightweight reviewer data and provenance manifest.
- `reports/metrics/` and `reports/tables/` — measured results and audit tables.
- `docs/FINAL_SCIENTIFIC_AUDIT.md` — scientific and reproducibility disposition.

## Reviewer quick start

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install -e .
python -m pytest
streamlit run dashboard\app.py
```

The tracked reviewer artifacts support the dashboard without the ignored raw CSV or generated full Parquet files. Reproducing measured training results requires downloading the pinned source snapshot and running the documented pipeline.
