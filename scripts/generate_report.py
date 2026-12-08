"""Build the final audited Markdown and PDF research report from measured artifacts."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
DOCS = ROOT / "docs"


def markdown_table(frame: pd.DataFrame, decimals: int = 3) -> str:
    def cell(value):
        return f"{value:.{decimals}f}" if isinstance(value, float) else str(value)
    rows = ["| " + " | ".join(map(str, frame.columns)) + " |", "| " + " | ".join(["---"] * len(frame.columns)) + " |"]
    rows.extend("| " + " | ".join(cell(v) for v in row) + " |" for row in frame.itertuples(index=False, name=None))
    return "\n".join(rows)


def load_data():
    read_json = lambda name: json.loads((REPORTS / name).read_text(encoding="utf-8"))
    predictions = pd.read_csv(REPORTS / "metrics/test_predictions.csv")
    columns = ["persistence", "hist_gradient_boosting", "validation_weighted_ensemble"]
    paired = predictions.loc[
        predictions.target.eq("temperature_celsius") & predictions.horizon_days.eq(1)
    ].dropna(subset=["target_value", *columns])
    rmse = paired[columns].sub(paired.target_value, axis=0).pow(2).mean().pow(0.5)
    one_day_paired = (
        f"On {len(paired):,} shared one-day temperature test rows, RMSE was "
        f"{rmse.persistence:.3f} °C for persistence, "
        f"{rmse.validation_weighted_ensemble:.3f} °C for the ensemble, and "
        f"{rmse.hist_gradient_boosting:.3f} °C for HistGradientBoosting. "
        f"The ensemble reduced RMSE by {100 * (1 - rmse.validation_weighted_ensemble / rmse.persistence):.1f}% versus persistence."
    )
    return {
        "one_day_paired": one_day_paired,
        "profile": read_json("tables/dataset_profile.json"),
        "cleaning": read_json("tables/cleaning_report.json"),
        "metrics": pd.read_csv(REPORTS / "metrics/model_metrics.csv"),
        "selected": pd.read_csv(REPORTS / "metrics/validation_selected_test_performance.csv"),
        "exploratory": pd.read_csv(REPORTS / "metrics/exploratory_best_test_models_by_task.csv"),
        "ensemble": pd.read_csv(REPORTS / "tables/ensemble_comparison.csv"),
        "anomaly": pd.read_csv(REPORTS / "tables/anomaly_method_comparison.csv"),
        "environment": pd.read_csv(REPORTS / "tables/environmental_associations.csv"),
        "importance": pd.read_csv(REPORTS / "metrics/permutation_feature_importance.csv"),
        "deep": read_json("metrics/deep_learning_metrics.json"),
    }


def build_markdown(d):
    p, c, m, selected, exploratory, ensemble, deep = (d[k] for k in ["profile","cleaning","metrics","selected","exploratory","ensemble","deep"])
    temp = exploratory[exploratory.target.eq("temperature_celsius")]
    precip = exploratory[exploratory.target.eq("precip_mm")]
    comparison = ensemble[["target","horizon_days","n","rmse","persistence_rmse","ensemble_rmse_improvement_vs_persistence_percent","best_individual","best_individual_rmse","ensemble_rmse_improvement_vs_best_individual_percent"]].copy()
    top_env = d["environment"].loc[d["environment"].spearman_pooled.abs().idxmax()]
    text = f"""# SkySense Climate Intelligence

**Final scientific audit release**

**Developer:** Md. Minhajul Islam  
**Assessment:** PM Accelerator Advanced Data Science Technical Assessment

**Release date:** 8 December 2026

## Executive summary

This study analyzes {p['observations']:,} weather API records across {p['unique_locations']:,} coordinate-level locations. It produces {c['after_rows']:,} latest-per-location daily snapshots and evaluates temperature and precipitation snapshot forecasts at 1, 3, and 7 calendar-day horizons. {d['one_day_paired']}

## Research objectives

The project tests leakage-safe global forecasting, examines anomalies and seasonal patterns, analyzes environmental associations, maps sampled locations, and compares complementary explainability methods. It treats every row as an API snapshot rather than a standardized daily meteorological observation.

## PM Accelerator mission

The official Product Manager Accelerator site describes a mission to break down financial barriers and improve educational fairness. Source: https://www.pmaccelerator.io/ (accessed 8 December 2026). This independent assessment does not imply sponsorship, ownership, or endorsement.

## Dataset provenance and version

- Kaggle dataset: `nelgiriyewithana/global-weather-repository`
- Kaggle version: {p.get('kaggle_version')}, published {p.get('kaggle_last_updated_utc')}
- File: `{p['source_file']}`, {p['source_bytes']:,} bytes
- SHA-256: `{p['sha256']}`
- Coverage: {p['earliest_timestamp'][:10]} through {p['latest_timestamp'][:10]}
- Timestamp meaning: `last_updated` is the API update timestamp, not a daily mean, extreme, or accumulation boundary.

## Cleaning and normalization

The pipeline consolidates {c['rows_removed']:,} repeated intraday snapshots, sets {sum(c['physical_range_violations_set_missing'].values()):,} range violations to missing, preserves plausible extremes, and performs no target imputation for evaluation. Reviewed translated country labels reduce unmapped continent rows from 893 to {c['unmapped_continent_rows']:,}. Seventeen one-row translated labels have implausible city-country combinations in the source; the pipeline maps their country label but does not silently rewrite the city.

## Temporal forecasting methodology

Target-date partitions reserve the last 60 days for test and the preceding 60 days for validation. Exact location-and-calendar joins create lags, so gaps never masquerade as one-day history. Rolling features exclude the current row. Imputation and scaling fit on training rows only. The validation period selects individual estimators, ensemble members and inverse-RMSE weights. Split-conformal intervals use validation residuals. The test period supplies final reporting only.

## Exploratory analysis

The report shows temperature and positive-precipitation distributions, reporting-location coverage beside pooled temperature, and sampled-city maps. Pooled sharp changes can reflect changing location composition.

## Anomaly detection

Robust location-month MAD flags complement a multivariate Isolation Forest. The 1% contamination setting defines a review budget, not labeled anomaly accuracy. The Isolation Forest flags {int(d['anomaly'].loc[d['anomaly'].method.eq('isolation_forest'),'flagged'].iloc[0]):,} of {int(d['anomaly'].loc[d['anomaly'].method.eq('isolation_forest'),'evaluated'].iloc[0]):,} sampled rows.

## Temperature results

{markdown_table(temp[['horizon_days','model','n','mae','rmse','r2','mase']])}

These rows are exploratory lowest test RMSE summaries and never drive model selection. The validation-selected test-performance table appears in the published metrics folder.

## Precipitation results

{markdown_table(precip[['horizon_days','model','n','mae','rmse','r2','mase','rain_f1']])}

Temperature errors use degrees Celsius and precipitation errors use millimeters per supplied snapshot. The report never averages or plots these unit-bearing errors on the same axis.

## Ensemble versus baseline and individual models

{markdown_table(comparison)}

Positive improvement means lower ensemble RMSE. The table preserves the published retrospective scores. Persistence is scored on rows with a valid lag, while the ensemble can score additional rows. Use the matched-row comparison in the executive summary for the one-day baseline comparison. At three and seven days, the full-period temperature ensemble improves on the strongest individual by 0.10% and 0.17%. The precipitation ensemble trails the strongest individual slightly at seven days.

## Statistical and deep learning results

ETS and ARIMA use a representative single location and therefore remain outside global rankings. The compact LSTM uses 14-day location-safe sequences, five inputs, train-only scaling, {deep['parameters']:,} parameters, {deep['epochs']} epochs and `{deep['device']}` hardware. It records {deep['rmse']:.3f} °C RMSE on {deep['n']:,} sequences. On exactly those origins and locations, persistence records {deep['matched_persistence']['rmse']:.3f} °C RMSE, so the LSTM improves RMSE by {deep['relative_rmse_improvement_vs_matched_persistence_percent']:.1f}%. This separate population does not establish superiority over the global tabular benchmark.

## Prediction intervals

The one-day temperature ensemble's nominal 90% split-conformal interval covers {m[(m.target=='temperature_celsius') & (m.horizon_days==1) & (m.model=='validation_weighted_ensemble') & (m.partition=='test')].interval_coverage.iloc[0]*100:.1f}% of held-out targets. Coverage reports empirical reliability, not a guarantee for future operational use.

## Explainability

Permutation importance uses validation rows. SHAP supplies a model-specific second view. Both rank lagged or rolling temperature history highly for one-day temperature. Importance describes predictive association, not physical causation.

## Climate and seasonal analysis

The 29-month window supports seasonal pattern analysis and available-period weather variability. It cannot establish long-term climate change. Country and continent summaries reflect sampled locations and observation counts rather than area-weighted national or continental means.

## Environmental and geospatial analysis

The strongest absolute pooled Spearman association is {top_env.spearman_pooled:.3f} between `{top_env.weather_variable}` and `{top_env.pollutant}` (n={int(top_env.n):,}). The corresponding within-location demeaned Pearson analysis reduces stable geographic confounding. Neither analysis supports causal claims. Maps show sampled coordinates without spatial interpolation.

## Discussion, limitations, and conclusion

Target-date partitions can include early test origins during validation. See [the scientific audit](../docs/FINAL_SCIENTIFIC_AUDIT.md#final-assessment-scope-review) for the origin-date sensitivity check and the pooled MASE scale limitation.

The verified results show useful short-horizon temperature skill and modest precipitation R². Sampling heterogeneity, API snapshot semantics, sparse extremes, source air-quality units, and a short time span constrain interpretation. The system supports retrospective research and reviewer exploration, not emergency warning or consequential operational decisions. The final audit confirms leakage-safe partitioning, unit-correct figures, validation-only ensemble weighting, matched-population LSTM comparison, and reproducible artifacts.

## Reproducibility

Create Python 3.10 environment, install `requirements.txt` and the editable package, run `python scripts/download_dataset.py`, verify the checksum, then run the pipeline and artifact scripts documented in README. A tracked lightweight reviewer mode opens the dashboard without raw or ignored Parquet data. Kaggle updates after version {p.get('kaggle_version')} will not reproduce identical metrics unless the checksum-pinned snapshot remains available.

## References

1. Elgiriyewithana, N. Global Weather Repository. Kaggle, version {p.get('kaggle_version')}. https://www.kaggle.com/datasets/nelgiriyewithana/global-weather-repository
2. Product Manager Accelerator. Official site. https://www.pmaccelerator.io/
3. Hyndman, R. J., and Athanasopoulos, G. Forecasting: Principles and Practice, 3rd ed. OTexts, 2021.
4. Lundberg, S. M., and Lee, S. I. A Unified Approach to Interpreting Model Predictions. NeurIPS, 2017.
5. Liu, F. T., Ting, K. M., and Zhou, Z. H. Isolation Forest. IEEE ICDM, 2008.
"""
    return text


def build_pdf(d, markdown_text):
    out = REPORTS / "SkySense_Climate_Intelligence_Report.pdf"
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="Cover", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=28, leading=34, textColor=colors.HexColor("#182833"), alignment=TA_CENTER, spaceAfter=16))
    styles.add(ParagraphStyle(name="H1x", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=17, leading=21, textColor=colors.HexColor("#176B87"), spaceAfter=8))
    styles.add(ParagraphStyle(name="H2x", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=12, leading=15, textColor=colors.HexColor("#182833"), spaceAfter=5))
    styles.add(ParagraphStyle(name="Bodyx", parent=styles["BodyText"], fontName="Helvetica", fontSize=9.3, leading=13.4, textColor=colors.HexColor("#263943"), spaceAfter=6))
    styles.add(ParagraphStyle(name="Smallx", parent=styles["BodyText"], fontName="Helvetica", fontSize=7.7, leading=10.2, textColor=colors.HexColor("#5D6D77"), spaceAfter=4))
    styles.add(ParagraphStyle(name="Callout", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=11, leading=15, textColor=colors.HexColor("#B55D3D"), borderColor=colors.HexColor("#D8C1B7"), borderWidth=1, borderPadding=8, backColor=colors.HexColor("#F7F3F0"), spaceAfter=8))
    doc = SimpleDocTemplate(str(out), pagesize=A4, rightMargin=42, leftMargin=42, topMargin=48, bottomMargin=42,
                            title="SkySense Climate Intelligence - Final Scientific Audit Release", author="Md. Minhajul Islam")
    story = []

    def h(text):
        story.append(Paragraph(text, styles["H1x"]))
        story.append(Spacer(1, 8))
    def h2(text): story.append(Paragraph(text, styles["H2x"]))
    def body(text, style="Bodyx"): story.append(Paragraph(text, styles[style]))
    def page(): story.append(PageBreak())
    def fig(name, max_w=6.75*inch, max_h=3.35*inch):
        path = REPORTS / "figures" / name
        if not path.exists(): return
        with PILImage.open(path) as im: width, height = im.size
        scale = min(max_w / width, max_h / height)
        story.append(Image(str(path), width=width*scale, height=height*scale)); story.append(Spacer(1, 5))
    def table(frame, widths=None, font=7.2):
        values = [list(frame.columns)] + [[f"{v:.3f}" if isinstance(v, float) else f"{v:,}" if isinstance(v, int) else str(v) for v in row] for row in frame.itertuples(index=False, name=None)]
        t = Table(values, colWidths=widths, repeatRows=1, hAlign="LEFT")
        t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#182833")),("TEXTCOLOR",(0,0),(-1,0),colors.white),
                               ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),("FONTNAME",(0,1),(-1,-1),"Helvetica"),
                               ("FONTSIZE",(0,0),(-1,-1),font),("LEADING",(0,0),(-1,-1),font+2),
                               ("GRID",(0,0),(-1,-1),.25,colors.HexColor("#C8D2D7")),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#F2F5F6")]),
                               ("VALIGN",(0,0),(-1,-1),"MIDDLE"), ("ALIGN",(2,1),(-1,-1),"RIGHT")]))
        story.append(t); story.append(Spacer(1, 7))

    p, c, m, selected, exploratory, ensemble, deep = (d[k] for k in ["profile","cleaning","metrics","selected","exploratory","ensemble","deep"])
    story += [Spacer(1, 1.05*inch), Paragraph("SkySense Climate Intelligence", styles["Cover"]),
              Paragraph("Final Scientific Audit and Assessment Release", styles["Title"]), Spacer(1, .35*inch),
              Paragraph("Global weather forecasting, anomaly analysis, environmental intelligence, and explainable machine learning", styles["Heading2"]),
              Spacer(1, .55*inch), Paragraph("Md. Minhajul Islam", styles["Heading2"]),
              Paragraph("PM Accelerator Advanced Data Science Technical Assessment", styles["BodyText"]),
              Paragraph("8 December 2026", styles["BodyText"]), Spacer(1, .65*inch),
              Paragraph(f"Verified source snapshot · Kaggle version {p.get('kaggle_version')} · SHA-256 {p['sha256'][:16]}…", styles["Smallx"])]
    page(); h("Executive summary")
    body(f"This study analyzes {p['observations']:,} weather API records across {p['unique_locations']:,} coordinate-level locations and evaluates temperature and precipitation snapshot forecasts at 1, 3, and 7 calendar-day horizons.")
    body(d["one_day_paired"], "Callout")
    h2("Research objectives"); body("The project tests leakage-safe forecasting, examines anomalies and seasonal patterns, analyzes environmental associations, maps sampled locations, and compares complementary explainability methods.")
    h2("PM Accelerator mission"); body("The official Product Manager Accelerator site describes a mission to break down financial barriers and improve educational fairness. This independent assessment does not imply sponsorship, ownership, or endorsement.")
    fig("global_temperature_timeseries.png", max_h=3.0*inch)
    page(); h("Dataset provenance and data quality")
    provenance = pd.DataFrame([{"Measure":"Kaggle version","Value":p.get("kaggle_version")},{"Measure":"Source rows","Value":p["observations"]},{"Measure":"Fields","Value":p["features"]},{"Measure":"Coordinate locations","Value":p["unique_locations"]},{"Measure":"Clean daily snapshots","Value":c["after_rows"]},{"Measure":"Rows consolidated","Value":c["rows_removed"]},{"Measure":"Range violations set missing","Value":sum(c["physical_range_violations_set_missing"].values())},{"Measure":"Unmapped continent rows","Value":c["unmapped_continent_rows"]}])
    table(provenance, [180, 220], 8)
    body(f"The checksum-pinned file spans {p['earliest_timestamp'][:10]} through {p['latest_timestamp'][:10]}. The pipeline interprets last_updated as an API update timestamp. It never relabels snapshots as daily means, extrema, or precipitation totals.")
    body(f"SHA-256: {p['sha256']}", "Smallx")
    fig("temperature_precipitation_distributions.png", max_h=3.1*inch)
    page(); h("Temporal forecasting methodology")
    body("Target-date partitions reserve the last 60 days for test and the preceding 60 days for validation. Exact location-and-calendar joins create lags, so gaps cannot masquerade as one-day history. Rolling features exclude the current row.")
    body("Training rows alone fit imputers and the Ridge scaler. Validation RMSE selects individual estimators, ensemble members and inverse-RMSE weights. Validation residuals calibrate split-conformal intervals. The test period supplies reporting only.")
    method = pd.DataFrame([{"Stage":"Features","Audit control":"Exact calendar lags; shifted rolling windows"},{"Stage":"Preprocessing","Audit control":"Training-only imputation and scaling"},{"Stage":"Selection","Audit control":"Validation RMSE only"},{"Stage":"Uncertainty","Audit control":"Validation residual quantile"},{"Stage":"Reporting","Audit control":"Target-specific held-out test rows"}])
    table(method, [105, 330], 8)
    h2("Models"); body("Baselines include persistence and a 30-day historical mean. Global estimators include Ridge, HistGradientBoosting and random forest. A validation-weighted ensemble combines the individual models. ETS, ARIMA and the compact LSTM remain clearly separated when their evaluation populations differ.")
    page(); h("Anomaly, seasonal, and spatial analysis")
    body("Location-and-month robust MAD flags complement a multivariate Isolation Forest. The 1% contamination setting defines a review budget and does not estimate labeled anomaly accuracy.")
    fig("anomaly_review_map.png", max_h=2.75*inch)
    fig("continent_seasonality.png", max_h=2.75*inch)
    page(); h("Temperature forecast results")
    temp = exploratory[exploratory.target.eq("temperature_celsius")][["horizon_days","model","n","mae","rmse","r2","mase"]].copy()
    temp.columns = ["Horizon","Exploratory lowest test RMSE","n","MAE °C","RMSE °C","R²","MASE"]
    table(temp, [42, 135, 52, 52, 52, 44, 48], 6.8)
    body("These lowest test values summarize outcomes after evaluation. They do not select models. The validation-selected performance table is published separately.", "Smallx")
    fig("temperature_rmse_by_horizon.png", max_h=2.85*inch)
    fig("temperature_mae_by_horizon.png", max_h=2.85*inch)
    page(); h("Precipitation forecast results")
    precip = exploratory[exploratory.target.eq("precip_mm")][["horizon_days","model","n","mae","rmse","r2","rain_f1"]].copy()
    precip.columns = ["Horizon","Exploratory lowest test RMSE","n","MAE mm","RMSE mm","R²","Rain F1"]
    table(precip, [42, 135, 52, 52, 52, 44, 48], 6.8)
    body("Precipitation values represent the supplied snapshot field. Temperature and precipitation errors use incompatible units and never share a unit-bearing axis.", "Smallx")
    fig("precip_mm_rmse_by_horizon.png", max_h=2.85*inch)
    fig("precip_mm_mae_by_horizon.png", max_h=2.85*inch)
    page(); h("Ensemble comparison")
    cmp = ensemble[["target","horizon_days","n","rmse","persistence_rmse","ensemble_rmse_improvement_vs_persistence_percent","best_individual","best_individual_rmse","ensemble_rmse_improvement_vs_best_individual_percent"]].copy()
    cmp.columns = ["Target","h","n","Ens. RMSE","Persist. RMSE","vs persist. %","Best individual","Indiv. RMSE","vs indiv. %"]
    table(cmp, [78, 24, 48, 48, 52, 50, 92, 48, 46], 5.8)
    body("Positive percentages indicate lower ensemble RMSE. The table preserves published scores. Persistence is scored on rows with a valid lag. The executive summary reports the matched-row one-day comparison.")
    fig("heldout_temperature_forecast.png", max_h=3.0*inch)
    page(); h("Statistical models and compact LSTM")
    body("ETS and ARIMA use a representative single location and remain outside the global rankings. The compact LSTM uses 14-day sequences within one location, five inputs, train-only normalization, temporal validation, 5,537 parameters and four CPU epochs.")
    deep_table = pd.DataFrame([{"Model":"Compact LSTM","Population":"60 top-coverage locations","Test n":deep["n"],"RMSE °C":deep["rmse"],"MAE °C":deep["mae"]},{"Model":"Matched persistence","Population":"Same origins and locations","Test n":deep["n"],"RMSE °C":deep["matched_persistence"]["rmse"],"MAE °C":deep["matched_persistence"]["mae"]}])
    table(deep_table, [90, 150, 55, 65, 65], 7.2)
    body(f"The LSTM reduces RMSE by {deep['relative_rmse_improvement_vs_matched_persistence_percent']:.1f}% against matched persistence. Its separate population prevents a fair superiority claim over the global tabular benchmark.", "Callout")
    fig("lstm_training_validation_loss.png", max_h=3.1*inch)
    page(); h("Prediction intervals and explainability")
    temp_ens = m[(m.target.eq("temperature_celsius")) & m.horizon_days.eq(1) & m.model.eq("validation_weighted_ensemble") & m.partition.eq("test")].iloc[0]
    body(f"The nominal 90% split-conformal interval covers {temp_ens.interval_coverage*100:.1f}% of one-day temperature targets and has a mean width of {temp_ens.interval_width:.3f} °C. Empirical test coverage describes this held-out period and does not guarantee future calibration.")
    fig("feature_importance.png", max_h=2.65*inch)
    fig("shap_feature_importance.png", max_h=2.65*inch)
    page(); h("Environmental and geospatial analysis")
    env = d["environment"]; top_env = env.loc[env.spearman_pooled.abs().idxmax()]
    body(f"The strongest absolute pooled Spearman association is {top_env.spearman_pooled:.3f} between {top_env.weather_variable} and {top_env.pollutant} across {int(top_env.n):,} rows. Within-location demeaning reduces stable geographic confounding. Neither view supports causal claims.")
    fig("correlation_heatmap.png", max_h=3.25*inch)
    fig("global_pm25_map.png", max_h=2.75*inch)
    page(); h("Geographic patterns and coverage")
    body("Country and continent summaries report observations and sampled locations. Maps show supplied coordinates without interpolation. Reviewed translations map previously unresolved country spellings while preserving suspicious one-row city-country pairings for audit.")
    fig("global_temperature_map.png", max_h=3.1*inch)
    fig("global_temperature_timeseries.png", max_h=2.75*inch)
    page(); h("Discussion, limitations, and conclusion")
    for text in [
        "The API snapshot schedule differs from a standardized observing network, and geographic coverage remains uneven.",
        "The 29-month period supports seasonal and available-period weather analysis, not climate-change attribution.",
        "Extreme rainfall remains sparse. Precipitation is the source snapshot field rather than a verified daily total.",
        "Air-quality values and calibration follow the source repository. Associations remain observational.",
        "Target-date partitions can include early test origins during validation. See docs/FINAL_SCIENTIFIC_AUDIT.md for the origin-date sensitivity check and the pooled MASE scale limitation.",
        "The models support retrospective assessment. They do not replace operational meteorological services or life-safety systems.",
    ]: body("• " + text)
    h2("Conclusion")
    body("The final audit confirms exact temporal alignment, training-only preprocessing, validation-only selection and weighting, unit-correct figures, empirical interval reporting, and matched-population deep-learning comparison. Temperature forecasts show useful short-horizon skill. Precipitation remains difficult and warrants cautious interpretation.")
    page(); h("Reproducibility and references")
    body("Use Python 3.10, install requirements.txt and the editable package, run the dataset downloader, verify the checksum, and execute the commands in README. The tracked reviewer sample opens the dashboard without the raw CSV or ignored Parquet files. A later Kaggle version will not reproduce identical metrics unless the version 1106 checksum-pinned snapshot remains available.")
    body("1. Elgiriyewithana, N. Global Weather Repository. Kaggle, version 1106. https://www.kaggle.com/datasets/nelgiriyewithana/global-weather-repository", "Smallx")
    body("2. Product Manager Accelerator. Official site. https://www.pmaccelerator.io/", "Smallx")
    body("3. Hyndman, R. J., and Athanasopoulos, G. Forecasting: Principles and Practice, 3rd ed. OTexts, 2021.", "Smallx")
    body("4. Lundberg, S. M., and Lee, S. I. A Unified Approach to Interpreting Model Predictions. NeurIPS, 2017.", "Smallx")
    body("5. Liu, F. T., Ting, K. M., and Zhou, Z. H. Isolation Forest. IEEE ICDM, 2008.", "Smallx")

    def footer(canvas, document):
        canvas.saveState(); canvas.setStrokeColor(colors.HexColor("#CBD5DA")); canvas.line(42, 31, A4[0]-42, 31)
        canvas.setFont("Helvetica", 7.5); canvas.setFillColor(colors.HexColor("#5D6D77"))
        canvas.drawString(42, 19, "SkySense Climate Intelligence · Final scientific audit release")
        canvas.drawRightString(A4[0]-42, 19, f"{document.page}"); canvas.restoreState()
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return out


def main():
    data = load_data()
    text = build_markdown(data)
    md_path = REPORTS / "SkySense_Climate_Intelligence_Report.md"
    md_path.write_text(text, encoding="utf-8")
    pdf_path = build_pdf(data, text)
    executive = text[text.index("## Executive summary"):text.index("## Research objectives")]
    DOCS.mkdir(exist_ok=True)
    (DOCS / "EXECUTIVE_FINDINGS.md").write_text(executive, encoding="utf-8")
    print(pdf_path); print(md_path)


if __name__ == "__main__":
    main()
