# Archived rehearsal outline

The submitted video uses the developer's original voice. [Watch the submitted demo](https://drive.google.com/file/d/1kpdYR836X_dR9r0k6W3hbyUyYlGuF9k6/view?usp=sharing)

1. **0–10 s — Research overview.** State the question: can leakage-safe global models beat transparent persistence baselines? Point to the checksum-pinned version 1106 snapshot and retrospective-use label.
2. **10–22 s — Dataset & quality.** Show 170,928 raw rows, 170,511 cleaned rows, 490 locations, 417 repeated intraday snapshots consolidated, 19 range violations set missing, and zero unmapped continent rows.
3. **22–32 s — Global weather explorer.** Change a location/date control and show that the map and time series respond. Explain that `last_updated` is an API snapshot timestamp, not a daily mean or total.
4. **32–42 s — Anomaly investigation.** Filter an anomaly method/region and open the review map. Call flags review candidates, not verified disasters.
5. **42–56 s — Model benchmarking.** Select temperature and show RMSE in °C; switch to precipitation and show RMSE in mm. State that validation selects models and that test minima are labeled exploratory.
6. **56–70 s — Forecasting laboratory.** Select target, horizon and location. Point to observed, retrospective ensemble and nominal 90% interval; quote its displayed sample size.
7. **70–80 s — Explainable AI.** Show permutation and SHAP rankings, describing association with predictions rather than causality.
8. **80–90 s — Environmental intelligence.** Show PM2.5 geography and paired pooled/within-location analyses; repeat the causal caveat.
9. **90–100 s — Findings & downloads.** Download links expose the 14-page report, final deck and metrics. Close with the passing CI badge and repository URL.

Recording checklist: 1080p, browser zoom 90–100%, hide credentials, show forecast origin/test label, and never call retrospective output live weather.
