"""Generate the reproducible Markdown and PDF scientific report from measured artifacts."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle, Image

ROOT = Path.cwd(); REPORTS = ROOT / "reports"; DOCS = ROOT / "docs"


def markdown_table(frame: pd.DataFrame, decimals: int = 3) -> str:
    def cell(value):
        if isinstance(value, float): return f"{value:.{decimals}f}"
        return str(value)
    rows = ["| " + " | ".join(map(str, frame.columns)) + " |",
            "| " + " | ".join(["---"] * len(frame.columns)) + " |"]
    rows += ["| " + " | ".join(cell(v) for v in row) + " |" for row in frame.itertuples(index=False, name=None)]
    return "\n".join(rows)


def measured():
    profile = json.loads((REPORTS / "tables/dataset_profile.json").read_text())
    cleaning = json.loads((REPORTS / "tables/cleaning_report.json").read_text())
    metrics = pd.read_csv(REPORTS / "metrics/model_metrics.csv")
    best = pd.read_csv(REPORTS / "metrics/best_models_by_task.csv")
    anomaly = pd.read_csv(REPORTS / "tables/anomaly_method_comparison.csv")
    env = pd.read_csv(REPORTS / "tables/environmental_associations.csv")
    importance = pd.read_csv(REPORTS / "metrics/permutation_feature_importance.csv")
    deep = json.loads((REPORTS / "metrics/deep_learning_metrics.json").read_text())
    return profile, cleaning, metrics, best, anomaly, env, importance, deep


def md_report(profile, cleaning, metrics, best, anomaly, env, importance, deep):
    test = metrics[metrics.partition.eq("test")]
    best_overall = test.sort_values("rmse").iloc[0]
    top_env = env.loc[env.spearman_pooled.abs().idxmax()]
    top_imp = importance[(importance.target == "temperature_celsius") & (importance.horizon_days == 1)].iloc[0]
    ensemble = test[test.model.eq("validation_weighted_ensemble")]
    persistence = test[test.model.eq("persistence")][["target", "horizon_days", "rmse"]].rename(columns={"rmse":"persistence_rmse"})
    comparison = ensemble.merge(persistence, on=["target", "horizon_days"])
    comparison["relative_rmse_change_percent"] = 100 * (comparison.rmse - comparison.persistence_rmse) / comparison.persistence_rmse
    text = f"""# SkySense Climate Intelligence: Global Weather Forecasting, Environmental Analytics, and Explainable Machine Learning

**Developer:** Md. Minhajul Islam  
**Generated:** 2026-12-08  
**Dataset:** Global Weather Repository by Nidula Elgiriyewithana, Kaggle  

## Executive summary

This study analyzed {profile['observations']:,} source observations with {profile['features']} fields across {profile['unique_countries']} country or territory labels and {profile['unique_locations']} coordinate-level locations. The snapshot covers {profile['earliest_timestamp'][:10]} through {profile['latest_timestamp'][:10]}. The cleaning pipeline produced {cleaning['after_rows']:,} latest-per-location daily snapshots and removed {cleaning['rows_removed']:,} duplicate intraday records or invalid rows.

The primary evaluation uses chronological target-date partitions. Model selection and ensemble weights use validation data only. The final test window remains untouched until evaluation. The lowest RMSE in the combined benchmark was {best_overall.rmse:.3f} for {best_overall.target} at {int(best_overall.horizon_days)} day(s) using {best_overall.model}. Cross-target RMSE values are not directly comparable because their units differ.

## PM Accelerator mission and attribution

The official Product Manager Accelerator site states that its mission includes breaking down financial barriers and improving educational fairness. Source: https://www.pmaccelerator.io/ (accessed 2026-12-08). This independent assessment project does not imply PM Accelerator sponsorship, ownership, or endorsement.

## Dataset and timestamp semantics

The assessment-required `last_updated` field represents the weather API record/update timestamp. A row is a snapshot at that time. The project keeps the latest record for each location and calendar date. It does not relabel snapshots as daily averages, daily extrema, or precipitation totals.

- SHA-256: `{profile['sha256']}`
- Raw observations: {profile['observations']:,}
- Raw fields: {profile['features']}
- Literal missing values: {sum(profile['missing_counts'].values()):,}
- Exact raw duplicate rows: {profile['exact_duplicate_rows']:,}

## Data cleaning and validation

The pipeline parses both timestamp representations, validates physical ranges, normalizes identifiers, replaces non-finite values, retains extreme but physically plausible weather, and maps countries to continents. It treats confirmed range violations as missing rather than automatically deleting extreme observations. There were {sum(cleaning['physical_range_violations_set_missing'].values()):,} physical-range violations set to missing and {cleaning['unmapped_continent_rows']:,} rows with transparent unmapped continent labels.

## Forecasting methodology

Targets are temperature in degrees Celsius and precipitation snapshots in millimeters at 1, 3, and 7 calendar-day horizons. Global models use exact calendar-aligned location lags, lagged rolling statistics, cyclic calendar terms, and coordinates. No feature uses the current target or a future observation. Baselines include persistence and a historical rolling mean. Machine-learning models include Ridge, histogram gradient boosting, and random forest. The ensemble combines compatible models using inverse validation RMSE weights. A split-conformal absolute-residual quantile produces 90% intervals.

## Measured model results

{markdown_table(best[['target','horizon_days','model','n','mae','rmse','r2','mase']])}

## Ensemble comparison with persistence

{markdown_table(comparison[['target','horizon_days','rmse','persistence_rmse','relative_rmse_change_percent']])}

Negative relative change means the ensemble reduced RMSE. Positive values are retained and discussed rather than hidden.

## Statistical and deep-learning experiments

Exponential smoothing and ARIMA are evaluated on the most complete representative location. Their metrics are not mixed into global rankings without the different population label. The LSTM uses 14-day location-safe sequences, train-only scaling, {deep['epochs']} epochs, {deep['parameters']:,} parameters, and `{deep['device']}`. Its held-out temperature RMSE was {deep['rmse']:.3f} on {deep['n']:,} sequences.

## Anomaly detection

The study combines location-and-month robust MAD rules with a multivariate Isolation Forest. The Isolation Forest contamination level is a review threshold, not a labeled accuracy estimate. It flagged {int(anomaly.loc[anomaly.method=='isolation_forest','flagged'].iloc[0]):,} of {int(anomaly.loc[anomaly.method=='isolation_forest','evaluated'].iloc[0]):,} sampled observations for review.

## Explainability

Permutation importance is calculated on validation data, and SHAP importance provides a model-specific second view. The leading one-day temperature permutation feature was `{top_imp.feature}`. Importance measures association with predictions and does not establish physical causation.

## Climate and environmental analysis

The roughly 29-month record supports seasonal and available-period weather analysis, not long-term climate-change attribution. Country and continent summaries represent sampled locations, not national-area averages. The largest absolute pooled Spearman weather-pollutant association was {top_env.spearman_pooled:.3f} between `{top_env.weather_variable}` and `{top_env.pollutant}` (n={int(top_env.n):,}). The report also provides within-location demeaned correlations to reduce location confounding. These observational associations do not establish causation.

## Limitations

- `last_updated` is an API snapshot timestamp and may differ from a standardized observation schedule.
- City sampling and coverage vary over time, which can affect pooled global summaries.
- Precipitation is modeled as the supplied snapshot measure, not asserted to be a daily total.
- Forecasts are retrospective research evaluations, not operational meteorological products.
- Unsupervised anomaly flags lack ground-truth labels.
- The time span is too short for climate-change attribution.

## Reproducibility

```powershell
python scripts\\download_dataset.py
python -m skysense.pipeline --config configs\\fast.json
python scripts\\run_deep_learning.py
python scripts\\run_explainability.py
python scripts\\generate_notebooks.py
python scripts\\generate_report.py
streamlit run dashboard\\app.py
pytest --cov=skysense
```

## References

1. Elgiriyewithana, N. Global Weather Repository. Kaggle. https://www.kaggle.com/datasets/nelgiriyewithana/global-weather-repository (accessed 2026-12-08).
2. Product Manager Accelerator. Official site. https://www.pmaccelerator.io/ (accessed 2026-12-08).
3. Hyndman, R. J., and Athanasopoulos, G. Forecasting: Principles and Practice, 3rd ed. OTexts, 2021.
4. Lundberg, S. M., and Lee, S. I. A Unified Approach to Interpreting Model Predictions. NeurIPS, 2017.
5. Liu, F. T., Ting, K. M., and Zhou, Z. H. Isolation Forest. IEEE ICDM, 2008.
"""
    return text


def build_pdf(markdown_text: str, best: pd.DataFrame):
    out = REPORTS / "SkySense_Climate_Intelligence_Report.pdf"
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=25, leading=31, textColor=colors.HexColor("#172A3A"), alignment=TA_CENTER, spaceAfter=20))
    styles.add(ParagraphStyle(name="Section", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=16, leading=20, textColor=colors.HexColor("#2D7DD2"), spaceBefore=14, spaceAfter=8))
    styles.add(ParagraphStyle(name="Body2", parent=styles["BodyText"], fontSize=9.5, leading=14, spaceAfter=7))
    doc = SimpleDocTemplate(str(out), pagesize=A4, rightMargin=48, leftMargin=48, topMargin=52, bottomMargin=48,
                            title="SkySense Climate Intelligence", author="Md. Minhajul Islam")
    story = [Spacer(1, 1.0*inch), Paragraph("SkySense Climate Intelligence", styles["CoverTitle"]),
             Paragraph("Global Weather Forecasting, Environmental Analytics, and Explainable Machine Learning", styles["Title"]),
             Spacer(1, .45*inch), Paragraph("Md. Minhajul Islam", styles["Heading2"]),
             Paragraph("PM Accelerator Data Science Technical Assessment", styles["BodyText"]),
             Paragraph("8 December 2026", styles["BodyText"]), PageBreak()]
    sections = markdown_text.split("\n## ")
    intro = sections[0].splitlines()[1:]
    for line in intro:
        if line.strip(): story.append(Paragraph(line.replace("**", ""), styles["Body2"]))
    image_map = {
        "Executive summary": "global_temperature_timeseries.png",
        "Data cleaning and validation": "temperature_precipitation_distributions.png",
        "Measured model results": "model_benchmark_rmse.png",
        "Explainability": "feature_importance.png",
        "Climate and environmental analysis": "continent_seasonality.png",
        "Anomaly detection": None,
    }
    for section in sections[1:]:
        lines = section.splitlines(); title = lines[0].strip()
        story.append(Paragraph(title, styles["Section"]))
        if title == "Measured model results":
            table_data = [["Target", "Horizon", "Model", "n", "MAE", "RMSE", "R2"]] + [
                [r.target, str(int(r.horizon_days)), r.model, f"{int(r.n):,}", f"{r.mae:.3f}", f"{r.rmse:.3f}", f"{r.r2:.3f}"] for _, r in best.iterrows()]
            table = Table(table_data, colWidths=[82, 46, 118, 55, 48, 48, 48], repeatRows=1)
            table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#172A3A")),("TEXTCOLOR",(0,0),(-1,0),colors.white),
                                       ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),("FONTSIZE",(0,0),(-1,-1),7.5),
                                       ("GRID",(0,0),(-1,-1),.3,colors.HexColor("#B8C8D8")),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#F1F6FA")])]))
            story += [table, Spacer(1, 8)]
        for line in lines[1:]:
            stripped = line.strip()
            if not stripped or stripped.startswith("|") or stripped.startswith("```"): continue
            if stripped.startswith("-"): stripped = "- " + stripped[1:].strip()
            story.append(Paragraph(stripped.replace("**", "").replace("`", ""), styles["Body2"]))
        image_name = image_map.get(title)
        if image_name:
            path = REPORTS / "figures" / image_name
            if path.exists():
                story += [Spacer(1, 6), Image(str(path), width=6.7*inch, height=2.8*inch), Spacer(1, 8)]

    def pages(canvas, document):
        canvas.saveState(); canvas.setFont("Helvetica", 8); canvas.setFillColor(colors.HexColor("#5D7184"))
        canvas.drawString(48, 24, "SkySense Climate Intelligence | Independent assessment")
        canvas.drawRightString(A4[0]-48, 24, f"Page {document.page}"); canvas.restoreState()
    doc.build(story, onFirstPage=pages, onLaterPages=pages)
    return out


def main():
    profile, cleaning, metrics, best, anomaly, env, importance, deep = measured()
    text = md_report(profile, cleaning, metrics, best, anomaly, env, importance, deep)
    md_path = REPORTS / "SkySense_Climate_Intelligence_Report.md"; md_path.write_text(text, encoding="utf-8")
    pdf_path = build_pdf(text, best)
    DOCS.mkdir(exist_ok=True)
    executive = text[text.index("## Executive summary"):text.index("## PM Accelerator mission")]
    (DOCS / "EXECUTIVE_FINDINGS.md").write_text(executive, encoding="utf-8")
    print(pdf_path); print(md_path)


if __name__ == "__main__":
    main()
