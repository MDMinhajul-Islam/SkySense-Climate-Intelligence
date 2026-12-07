import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { Presentation, PresentationFile, FileBlob } from "@oai/artifact-tool";

const workspaceDir = process.cwd();
const SKILL_DIR = process.env.SKILL_DIR;
const RUNTIME_PYTHON = process.env.RUNTIME_PYTHON;
const FINAL_PPTX = path.join(workspaceDir, "presentation", "SkySense_Research_Presentation_v3.pptx");
const buildDir = path.join(workspaceDir, ".presentation-build");
const previewDir = path.join(buildDir, "previews");
await fs.mkdir(previewDir, { recursive: true });
const data = JSON.parse(await fs.readFile(path.join(workspaceDir, "presentation", "presentation_data.json"), "utf8"));
const { finalizePresentation, makeSpeakerNotesParagraphs } = await import(pathToFileURL(
  path.join(SKILL_DIR, "container_tools", "artifact_tool_utils.mjs")
).href);

const W = 1280, H = 720;
const C = { navy: "#0B2035", ink: "#172A3A", blue: "#2D7DD2", sky: "#DCEEFF", coral: "#EF8354", pale: "#F4F8FB", white: "#FFFFFF", muted: "#5D7184", line: "#BFD0DF", green: "#2A9D8F", red: "#C00000" };
const FONT = "Arial";
const presentation = Presentation.create({ slideSize: { width: W, height: H } });

function box(slide, position, fill = "none", line = "none", radius = false) {
  return slide.shapes.add({ geometry: radius ? "roundRect" : "rect", position, fill,
    line: { style: "solid", fill: line, width: line === "none" ? 0 : 1 }, ...(radius ? { borderRadius: "rounded-xl" } : {}) });
}
function text(slide, value, position, size = 18, color = C.ink, bold = false, align = "left", name = undefined) {
  const shape = slide.shapes.add({ geometry: "textbox", name, position, fill: "none", line: { style: "solid", fill: "none", width: 0 } });
  shape.text = String(value);
  shape.text.style = { fontFamily: FONT, fontSize: `${size}pt`, color, bold, textAlign: align, verticalAlign: "middle" };
  return shape;
}
function image(slide, rel, position, fit = "contain", alt = "Research figure") {
  return fs.readFile(path.join(workspaceDir, rel)).then(bytes => slide.images.add({
    blob: bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength), contentType: "image/png", alt, fit, position
  }));
}
function footer(slide, number, source = "Source: SkySense verified research artifacts, 8 Dec 2026") {
  box(slide, { left: 56, top: 680, width: 1168, height: 1 }, C.line);
  text(slide, source, { left: 56, top: 684, width: 1050, height: 22 }, 8.5, C.muted);
  text(slide, number, { left: 1160, top: 682, width: 60, height: 24 }, 9, C.muted, false, "right");
}
function title(slide, headline, subtitle, number, section = "SKYSENSE RESEARCH") {
  slide.background.fill = C.white;
  text(slide, section, { left: 56, top: 34, width: 500, height: 24 }, 10, C.blue, true);
  const longTitle = headline.length > 62;
  text(slide, headline, { left: 56, top: 62, width: 1165, height: longTitle ? 70 : 54 }, longTitle ? 24 : 29, C.ink, true, "left", "Title");
  if (subtitle) text(slide, subtitle, { left: 56, top: longTitle ? 134 : 120, width: 1165, height: 32 }, 14.5, C.muted, false, "left", "Subtitle");
  footer(slide, number);
}
function panel(slide, x, y, w, h, heading, body, accent = C.blue) {
  box(slide, { left: x, top: y, width: w, height: h }, C.pale, C.line, true);
  box(slide, { left: x, top: y, width: 7, height: h }, accent);
  text(slide, heading, { left: x + 24, top: y + 16, width: w - 40, height: 30 }, 16, C.ink, true);
  text(slide, body, { left: x + 24, top: y + 52, width: w - 40, height: h - 66 }, 13, C.muted);
}
function notes(slide, cues, sources = ["SkySense generated artifacts in this repository."]) {
  slide.speakerNotes.text = makeSpeakerNotesParagraphs({ cues, sources });
}
function addSlide(headline, subtitle, section) {
  const slide = presentation.slides.add();
  title(slide, headline, subtitle, presentation.slides.items.length, section);
  return slide;
}
function fmt(n, d=2) { return Number(n).toFixed(d); }
function metric(target, horizon, model) { return data.test.find(r => r.target === target && Number(r.horizon_days) === horizon && r.model === model); }

// 1 Cover
{
  const slide = presentation.slides.add(); slide.background.fill = C.navy;
  await image(slide, "presentation/assets/climate_cover.png", { left: 0, top: 0, width: W, height: H }, "cover", "Decorative illustration of global weather data and forecasting");
  box(slide, { left: 0, top: 0, width: 570, height: H }, C.navy);
  text(slide, "SKYSENSE", { left: 62, top: 62, width: 420, height: 34 }, 13, C.sky, true);
  text(slide, "Climate Intelligence", { left: 62, top: 145, width: 455, height: 110 }, 42, C.white, true, "left", "Title");
  text(slide, "Global weather forecasting, environmental analytics, and explainable machine learning", { left: 62, top: 278, width: 430, height: 110 }, 19, C.sky);
  box(slide, { left: 62, top: 422, width: 88, height: 5 }, C.coral);
  text(slide, "Md. Minhajul Islam", { left: 62, top: 458, width: 420, height: 32 }, 16, C.white, true);
  text(slide, "PM Accelerator Data Science Technical Assessment\n8 December 2026", { left: 62, top: 500, width: 430, height: 66 }, 12.5, C.sky);
  text(slide, "Cover illustration generated for this presentation", { left: 62, top: 666, width: 430, height: 20 }, 8, C.sky);
  notes(slide, ["Open with the research question: can leakage-safe global models improve on transparent weather baselines?"], ["Decorative cover illustration generated with OpenAI ImageGen, 8 Dec 2026."]);
}

// 2 Objectives
{
  const s = addSlide("The study tests forecast skill without overstating climate evidence", "Mandatory assessment questions guide the analysis and the limitations", "RESEARCH OBJECTIVES");
  panel(s, 56, 188, 360, 410, "Forecast", "Predict temperature and precipitation snapshots 1, 3, and 7 calendar days ahead. Compare every model with persistence and rolling history.", C.coral);
  panel(s, 460, 188, 360, 410, "Explain", "Identify which historical signals drive forecasts. Compare permutation and SHAP importance, then inspect where errors vary.", C.blue);
  panel(s, 864, 188, 360, 410, "Interpret carefully", "Map sampled locations, screen anomalies, and study weather-air-quality associations. Describe 29 months of variability without climate-change attribution.", C.green);
  notes(s, ["The research design separates predictive evaluation from descriptive environmental analysis."], ["Assessment brief supplied by the developer."]);
}

// 3 PM mission
{
  const s = addSlide("PM Accelerator's mission centers education access", "Independent assessment work; no sponsorship, ownership, or endorsement is implied", "ASSESSMENT CONTEXT");
  text(s, "“Break down financial barriers and achieve educational fairness.”", { left: 110, top: 220, width: 1060, height: 105 }, 28, C.navy, true, "center");
  box(s, { left: 520, top: 350, width: 240, height: 5 }, C.coral);
  text(s, "This project makes the full evidence chain inspectable: dataset checksum, cleaning decisions, split logic, model metadata, test predictions, notebooks, report, and dashboard.", { left: 180, top: 392, width: 920, height: 105 }, 18, C.muted, false, "center");
  notes(s, ["Connect the mission to reproducibility and open technical evidence, not to an endorsement claim."], ["Product Manager Accelerator official site, https://www.pmaccelerator.io/, accessed 8 Dec 2026."]);
}

// 4 Dataset
{
  const p=data.profile; const s=addSlide(`${Number(p.observations).toLocaleString()} weather records cover 490 sampled locations`, `${p.earliest_timestamp.slice(0,10)} to ${p.latest_timestamp.slice(0,10)}; 41 fields include weather, coordinates, astronomy, and air quality`, "DATASET");
  panel(s, 56, 190, 260, 165, "Records", Number(p.observations).toLocaleString(), C.blue);
  panel(s, 338, 190, 260, 165, "Locations", Number(p.unique_locations).toLocaleString(), C.coral);
  panel(s, 620, 190, 260, 165, "Country labels", Number(p.unique_countries).toLocaleString(), C.green);
  panel(s, 902, 190, 322, 165, "Raw missing values", Object.values(p.missing_counts).reduce((a,b)=>a+Number(b),0).toLocaleString(), C.blue);
  text(s, "Timestamp semantics", { left: 56, top: 390, width: 300, height: 30 }, 17, C.ink, true);
  text(s, "last_updated records the API update/snapshot time. The study retains the latest location snapshot on each calendar date. It does not relabel a snapshot as a daily mean, maximum, minimum, or precipitation total.", { left: 56, top: 428, width: 1160, height: 100 }, 17, C.muted);
  text(s, `SHA-256  ${p.sha256}`, { left: 56, top: 565, width: 1160, height: 28 }, 10, C.muted);
  notes(s, ["The timestamp interpretation determines every target and prevents unsupported daily-total claims."], ["Global Weather Repository by Nidula Elgiriyewithana, Kaggle snapshot downloaded 8 Dec 2026."]);
}

// 5 Pipeline
{
  const s=addSlide("Target-date partitioning keeps future information out of model selection", "Every feature, transformation, model choice, ensemble weight, and interval follows the forecast origin", "RESEARCH PIPELINE");
  const steps=["Raw CSV\nchecksum","Latest daily\nsnapshot","Calendar lags\nand rolls","Train\nperiod","Validation\nselection","Untouched\ntest"];
  steps.forEach((v,i)=>{ const x=56+i*194; box(s,{left:x,top:270,width:154,height:110},i<3?C.pale:(i===3?C.sky:(i===4?"#FFE9DF":"#E5F5F1")),C.line,true); text(s,v,{left:x+10,top:286,width:134,height:76},15,C.ink,true,"center"); if(i<5){ text(s,"›",{left:x+160,top:300,width:28,height:40},28,C.blue,true,"center"); }});
  text(s, "Target dates define the split boundaries. An h-day label enters the partition containing origin date + h, so horizons cannot straddle evaluation periods.", { left: 128, top: 445, width: 1024, height: 80 }, 18, C.muted, false, "center");
  notes(s, ["Stress that random train-test splitting never supports the primary metrics."], ["src/skysense/features.py and tests/test_features.py."]);
}

// 6 Cleaning
{
  const c=data.cleaning; const s=addSlide(`${Number(c.after_rows).toLocaleString()} daily snapshots remain after deterministic cleaning`, `${Number(c.rows_removed).toLocaleString()} rows were consolidated or removed; physical-range issues become missing rather than invented values`, "DATA QUALITY");
  await image(s,"reports/figures/temperature_precipitation_distributions.png",{left:56,top:185,width:720,height:430},"contain","Temperature and precipitation distributions");
  panel(s, 820, 195, 404, 135, "Physical validation", `${Object.values(c.physical_range_violations_set_missing).reduce((a,b)=>a+Number(b),0)} confirmed range violations set missing`, C.coral);
  panel(s, 820, 355, 404, 110, "Duplicate control", `${Number(c.duplicate_location_date_rows_reviewed).toLocaleString()} rows participated in repeated location-date groups`, C.blue);
  panel(s, 820, 490, 404, 120, "Geographic transparency", `${Number(c.unmapped_continent_rows).toLocaleString()} rows retain an Unmapped continent label`, C.green);
  notes(s, ["Extreme but plausible weather stays in the dataset. Only explicit physical-range violations become missing."], ["reports/tables/cleaning_report.json."]);
}

// 7 EDA
{
  const s=addSlide("Global summaries show strong seasonality and uneven observation composition", "Pooled time series describe available locations on each date, not a fixed global climate index", "EXPLORATORY ANALYSIS");
  await image(s,"reports/figures/global_temperature_timeseries.png",{left:56,top:185,width:1168,height:430},"contain","Available-location global temperature time series");
  notes(s,["Coverage and location composition change over time, so the pooled line should not support a climate trend claim."],["reports/figures/global_temperature_timeseries.png; source data in processed Parquet."]);
}

// 8 anomalies
{
  const iso=data.anomaly.find(r=>r.method==="isolation_forest"); const s=addSlide(`${Number(iso.flagged).toLocaleString()} sampled observations enter multivariate anomaly review`, "Seasonal location MAD flags add context; no ground-truth labels support an accuracy claim", "ANOMALY DETECTION");
  panel(s,56,200,360,330,"Isolation Forest",`Scores ${Number(iso.evaluated).toLocaleString()} sampled observations across weather and pollution variables. A 1% contamination setting defines review capacity.`,C.blue);
  panel(s,460,200,360,330,"Seasonal location MAD","Compares each value with the same location and calendar month. This avoids calling normal tropical warmth anomalous against a colder global baseline.",C.coral);
  panel(s,864,200,360,330,"Review labels","Multi-method cases deserve inspection. A flag can indicate unusual weather, a pollution spike, or a data-quality issue.",C.green);
  notes(s,["Unsupervised methods rank review candidates. They do not establish whether an event is meteorologically extreme."],["reports/tables/anomaly_method_comparison.csv."]);
}

// 9 features
{
  const s=addSlide("Exact calendar joins prevent missing dates from becoming false one-day lags", "Historical signals use each location only and rolling windows shift before aggregation", "FEATURE ENGINEERING");
  panel(s,56,190,350,400,"History","Exact 1, 2, 3, 7, 14, and 30-day lags for target and weather variables. A missing calendar date produces a missing feature.",C.blue);
  panel(s,465,190,350,400,"Context","Shifted rolling means and standard deviations, seasonal sine/cosine terms, latitude, and longitude.",C.coral);
  panel(s,874,190,350,400,"Prediction time","No current target, future weather, future pollution, future interpolation, or full-dataset normalization enters a forecast.",C.green);
  notes(s,["Tests verify a missing day cannot silently turn the previous row into a one-day lag."],["experiments/feature_manifest.json and tests/test_features.py."]);
}

// 10 evaluation
{
  const s=addSlide("The final 60 target dates remain untouched until model evaluation", "A preceding 60-day validation window selects models, weights the ensemble, and calibrates intervals", "EVALUATION");
  panel(s,80,210,340,290,"Regression metrics","MAE, RMSE, MSE, R2, SMAPE, and MASE. Temperature MAPE is excluded because Celsius crosses zero.",C.blue);
  panel(s,470,210,340,290,"Rain occurrence","Predicted amounts above 0.05 mm support precision, recall, and F1 reporting alongside magnitude errors.",C.coral);
  panel(s,860,210,340,290,"Uncertainty","The 90th percentile of validation absolute residuals defines split-conformal intervals evaluated on test data.",C.green);
  notes(s,["Cross-target RMSE values use different units and should never be ranked against each other."],["src/skysense/evaluation.py and model metadata JSON files."]);
}

// 11 native model charts
{
  const s=addSlide("No model earns selection without beating or contextualizing persistence", "Test RMSE shown separately for temperature and precipitation because the units differ", "MODEL BENCHMARK");
  const models=["persistence","ridge","hist_gradient_boosting","random_forest","validation_weighted_ensemble"];
  const names=["Persistence","Ridge","Hist. boost","Random forest","Ensemble"];
  const cats=["1 day","3 days","7 days"];
  const makeSeries=(target)=>models.map((m,i)=>({name:names[i],values:[1,3,7].map(h=>Number(Number(metric(target,h,m)?.rmse ?? 0).toFixed(3))),fill:[C.muted,C.blue,C.coral,C.green,C.navy][i]}));
  text(s,"Temperature RMSE (°C)",{left:56,top:185,width:540,height:28},15,C.ink,true);
  const ch1=s.charts.add("bar",{position:{left:56,top:220,width:550,height:360},categories:cats,series:makeSeries("temperature_celsius"),hasLegend:true,dataLabels:{showValue:false},yAxis:{majorGridlines:{style:"solid",fill:C.line,width:1}}});
  text(s,"Precipitation RMSE (mm snapshot)",{left:650,top:185,width:574,height:28},15,C.ink,true);
  const ch2=s.charts.add("bar",{position:{left:650,top:220,width:574,height:360},categories:cats,series:makeSeries("precip_mm"),hasLegend:true,dataLabels:{showValue:false},yAxis:{majorGridlines:{style:"solid",fill:C.line,width:1}}});
  notes(s,["Read each target panel separately. Ensemble results can improve, match, or trail the best single model."],["reports/metrics/model_metrics.csv, test partition."]);
}

// 12 ensemble
{
  const t1=metric("temperature_celsius",1,"validation_weighted_ensemble"), p1=metric("temperature_celsius",1,"persistence");
  const r1=metric("precip_mm",1,"validation_weighted_ensemble"), rp=metric("precip_mm",1,"persistence");
  const s=addSlide("Validation weighting gives the ensemble an honest chance to fail", "Weights use inverse validation RMSE; the test set never tunes ensemble composition", "ENSEMBLE AND UNCERTAINTY");
  panel(s,56,205,540,180,"Temperature, 1 day",`Ensemble RMSE ${fmt(t1.rmse,3)} °C\nPersistence RMSE ${fmt(p1.rmse,3)} °C\n90% interval coverage ${t1.interval_coverage!==""?fmt(100*t1.interval_coverage,1)+"%":"reported in metrics"}`,C.coral);
  panel(s,628,205,596,180,"Precipitation, 1 day",`Ensemble RMSE ${fmt(r1.rmse,3)} mm\nPersistence RMSE ${fmt(rp.rmse,3)} mm\nRain occurrence F1 ${fmt(r1.rain_f1,3)}`,C.blue);
  text(s,"The project reports every horizon, including cases where averaging does not improve the best component. This prevents a selective ensemble-success narrative.",{left:120,top:445,width:1040,height:90},18,C.muted,false,"center");
  notes(s,["The ensemble method is simple enough to audit and uses no test feedback."],["Model metadata JSON and reports/metrics/model_metrics.csv."]);
}

// 13 DL
{
  const d=data.deep; const s=addSlide(`The LSTM records ${fmt(d.rmse,3)} °C RMSE`, `${Number(d.n).toLocaleString()} held-out sequences, ${d.parameters.toLocaleString()} parameters, ${d.epochs} epochs, ${d.sequence_days}-day context, ${d.device.toUpperCase()} training`, "DEEP LEARNING");
  panel(s,56,205,360,330,"Sequence safety","Each sequence stays within one location, covers consecutive calendar days, and predicts the next temperature snapshot.",C.blue);
  panel(s,460,205,360,330,"Train-only scaling","Feature and target scalers use training sequences. Validation loss selects the saved epoch state.",C.coral);
  panel(s,864,205,360,330,"Interpretation","The deep model remains a benchmark. It earns no superiority claim unless its matching test population supports one.",C.green);
  notes(s,["The isolated environment installed a CPU-only PyTorch wheel; the available RTX 3050 was therefore not used."],["reports/metrics/deep_learning_metrics.json."]);
}

// 14 explainability
{
  const s=addSlide("Lagged weather history dominates the one-day temperature explanation", "Permutation importance and SHAP provide complementary global views on validation data", "EXPLAINABLE AI");
  await image(s,"reports/figures/feature_importance.png",{left:56,top:185,width:740,height:430},"contain","Temperature permutation feature importance");
  const p=data.top_permutation.find(r=>r.target==="temperature_celsius"&&Number(r.horizon_days)===1);
  const h=data.top_shap.find(r=>r.target==="temperature_celsius"&&Number(r.horizon_days)===1);
  panel(s,830,220,394,145,"Permutation leader",p?.feature ?? "See artifact",C.blue);
  panel(s,830,395,394,145,"SHAP leader",h?.feature ?? "See artifact",C.coral);
  text(s,"Importance explains model behavior, not physical causation.",{left:830,top:560,width:394,height:42},11,C.muted);
  notes(s,["Different importance methods can rank correlated lag features differently. Agreement matters more than identical order."],["reports/metrics/permutation_feature_importance.csv and shap_feature_importance.csv."]);
}

// 15 climate
{
  const s=addSlide("Continental seasonality is visible, but 29 months cannot establish climate change", "Available-period weather variability is the scientifically supported claim", "CLIMATE PATTERNS");
  await image(s,"reports/figures/continent_seasonality.png",{left:56,top:180,width:1168,height:440},"contain","Monthly temperature pattern by continent");
  notes(s,["Sampling represents cities in the dataset and does not provide an area-weighted continental temperature index."],["reports/tables/seasonal_patterns.csv."]);
}

// 16 environment
{
  const e=data.top_environmental[0]; const s=addSlide(`The strongest pooled weather-pollutant rank correlation is ${fmt(e.spearman_pooled,3)}`, `${e.weather_variable} with ${e.pollutant}; n=${Number(e.n).toLocaleString()} observations`, "ENVIRONMENTAL ANALYSIS");
  await image(s,"reports/figures/correlation_heatmap.png",{left:56,top:180,width:720,height:440},"contain","Weather and air quality correlation heatmap");
  panel(s,820,205,404,165,"Confounding check",`Within-location demeaned Pearson: ${fmt(e.pearson_within_location_demeaned,3)}\nPooled Pearson: ${fmt(e.pearson_pooled,3)}`,C.blue);
  panel(s,820,405,404,165,"Interpretation","Location and season still confound observational associations. Correlation does not establish that weather causes pollution changes.",C.coral);
  notes(s,["The within-location result removes stable location means but does not solve all time-varying confounding."],["reports/tables/environmental_associations.csv."]);
}

// 17 geospatial
{
  const s=addSlide("Global maps show sampled cities, not nationally representative surfaces", "Every country and continent summary carries observation and location counts", "GEOSPATIAL ANALYSIS");
  await image(s,"reports/figures/global_temperature_map.png",{left:56,top:178,width:1168,height:445},"contain","Latest global temperature snapshot map");
  notes(s,["Unmapped labels remain transparent. The map avoids interpolating city samples into unsupported national coverage."],["reports/tables/country_geospatial_summary.csv."]);
}

// 18 dashboard
{
  const s=addSlide("The dashboard exposes evidence, provenance, and forecast limitations", "Twelve analytical sections load only generated research artifacts", "INTERACTIVE DASHBOARD");
  const labels=["Overview","Data Quality","EDA","Global Map","Anomalies","Climate","Environment","Forecasting","Benchmark","Explainability","Findings","About"];
  labels.forEach((v,i)=>{ const col=i%4,row=Math.floor(i/4); panel(s,56+col*292,190+row*132,264,104,v,["measured artifacts","filters and context","explicit limitations"][row], [C.blue,C.coral,C.green,C.navy][col]); });
  notes(s,["The simulator returns retrospective held-out predictions and displays forecast origin, target date, units, and interval."],["dashboard/app.py."]);
}

// 19 limitations
{
  const s=addSlide("Six limitations define where these results should and should not travel", "The model card treats unsupported use as a research risk", "LIMITATIONS");
  const items=[
    ["Snapshot timing","API update times vary across locations."],["Coverage","City composition changes across dates."],
    ["Precipitation","The supplied measure may not be a daily total."],["Climate span","29 months cannot support climate attribution."],
    ["Anomaly labels","Unsupervised flags lack ground truth."],["Operational use","Research forecasts do not replace weather services."]];
  items.forEach((it,i)=>{const col=i%2,row=Math.floor(i/2);panel(s,56+col*594,185+row*142,560,112,it[0],it[1],i%2?C.coral:C.blue);});
  notes(s,["These limitations appear in the report, dashboard, API semantics, and model card."],["docs/KNOWN_LIMITATIONS.md and docs/MODEL_CARD.md."]);
}

// 20 conclusion
{
  const s=addSlide("SkySense delivers a reproducible evidence chain from raw snapshot to decision", "The strongest result is disciplined evaluation: baselines stay visible, failures remain reported, and every claim traces to an artifact", "CONCLUSION");
  panel(s,90,220,320,285,"Reproduce","One command rebuilds cleaning, analysis, six forecast tasks, ensembles, intervals, and figures.",C.blue);
  panel(s,480,220,320,285,"Inspect","Executed notebooks, metadata, test predictions, SHAP, report, and dashboard expose the evidence.",C.coral);
  panel(s,870,220,320,285,"Extend","The API contract supports future SkySense AI integration without modifying that separate project.",C.green);
  text(s,"Next action: refresh GitHub authentication, publish the verified repository, and record the 90-second demo.",{left:170,top:560,width:940,height:45},17,C.navy,true,"center");
  notes(s,["Close by offering a live dashboard walkthrough and the exact reproducibility command."],["README.md and docs/ASSESSMENT_CHECKLIST.md."]);
}

for (const [i, slide] of presentation.slides.items.entries()) {
  const blob = await presentation.export({ slide, format: "png", scale: 1 });
  await fs.writeFile(path.join(previewDir, `slide-${String(i+1).padStart(2,"0")}.png`), new Uint8Array(await blob.arrayBuffer()));
}
const montage = await presentation.export({ format: "webp", montage: true });
await fs.writeFile(path.join(buildDir, "deck-montage.webp"), new Uint8Array(await montage.arrayBuffer()));

const requirements = {
  workspaceDir,
  explicitTotalSlideCount: 20,
  requiredNativeTableOwnerSlides: [],
  requiredNativeChartOwnerSlides: [11],
  materializeLiteralChartWorkbooks: true,
  chartSources: {
    "ppt/slides/charts/chart1.xml": "SkySense model_metrics.csv, test partition, temperature_celsius RMSE by model and horizon.",
    "ppt/slides/charts/chart2.xml": "SkySense model_metrics.csv, test partition, precip_mm RMSE by model and horizon."
  },
};
const candidatePath = path.join(buildDir, "candidate.pptx");
await (await PresentationFile.exportPptx(presentation)).save(candidatePath);
await finalizePresentation({
  ...requirements,
  candidatePath,
  finalPath: FINAL_PPTX,
  pythonExecutable: RUNTIME_PYTHON,
  integrityValidatorPath: path.join(SKILL_DIR,"container_tools","inspect_presentation_package_integrity.py"),
  layoutValidatorPath: path.join(SKILL_DIR,"container_tools","inspect_presentation_layout_geometry.py"),
  layoutArgs: ["--expected-slide-size-emu","12192000,6858000","--validate-bullet-geometry"],
  fontPolicy: { basis: "design", families: [FONT] },
  verifyArtifactToolImport: true,
  receiptPath: path.join(buildDir,"SkySense_Research_Presentation_v3.validation.json")
});

const finalDeck = await PresentationFile.importPptx(await FileBlob.load(FINAL_PPTX));
const finalDir = path.join(buildDir,"final-render"); await fs.mkdir(finalDir,{recursive:true});
for (const [i, slide] of finalDeck.slides.items.entries()) {
  const blob = await finalDeck.export({ slide, format: "png", scale: 1 });
  await fs.writeFile(path.join(finalDir,`slide-${String(i+1).padStart(2,"0")}.png`),new Uint8Array(await blob.arrayBuffer()));
}
console.log(FINAL_PPTX);
