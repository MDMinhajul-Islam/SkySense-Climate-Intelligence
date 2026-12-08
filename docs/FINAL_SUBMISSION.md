# Final submission

Submission date: 8 December 2026.

## Primary artifacts

- `reports/SkySense_Climate_Intelligence_Report.pdf` — 14-page final research report.
- [Watch the 118-second demo of Python source and measured results](https://cdn.jsdelivr.net/gh/MDMinhajul-Islam/SkySense-Climate-Intelligence@b296927137a15334f6836902691e61d8f1da0b5c/demo/SkySense_Climate_Intelligence_Final_Demo.mp4) or [download the GitHub copy](../demo/SkySense_Climate_Intelligence_Final_Demo.mp4).
- [Assessment requirement and evidence map](ASSESSMENT_CHECKLIST.md).
- [Evaluation boundary and origin-date sensitivity check](FINAL_SCIENTIFIC_AUDIT.md#final-assessment-scope-review).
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

## Supplementary material

- [Research viewer](https://skysense-climate-intelligence.streamlit.app/).
- [Existing research presentation](../presentation/SkySense_Research_Presentation.pptx), with dashboard material from the earlier release.

The optional Streamlit viewer uses tracked artifacts and follows `main`. [Deployment and browser verification](LIVE_DEPLOYMENT.md)
