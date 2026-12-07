# SkySense demonstration narration

Duration target: 118 seconds. The voiced edition uses a clearly disclosed synthetic Windows text-to-speech voice; it does not imitate Md. Minhajul Islam or any other person.

## 0:00–0:08 — Introduction

SkySense Climate Intelligence, developed by Md. Minhajul Islam, is a reproducible global weather forecasting study for the PM Accelerator assessment.

## 0:08–0:25 — Dataset and preprocessing

The verified snapshot contains 170,928 observations, 41 features, 490 coordinate locations, and 211 country or territory labels. Records are ordered by last-updated time. The pipeline consolidates repeated intraday snapshots, flags physical-range violations, and uses chronological train, validation, and test windows to prevent leakage.

## 0:25–0:40 — Advanced exploration

Exploration separates temperature and precipitation distributions, tracks reporting coverage beside historical trends, and examines correlations without causal claims. Isolation Forest and multi-method anomaly flags support review, while geographic maps show the sampled global footprint rather than interpolated national conditions.

## 0:40–1:05 — Forecasting models

Forecast benchmarks compare persistence, rolling and statistical baselines with Ridge, Random Forest, Histogram Gradient Boosting, and a validation-weighted ensemble. Temperature and precipitation remain on separate, correctly labeled axes. Held-out temperature RMSE is 2.656 degrees Celsius at one day, 2.758 at three days, and 2.798 at seven days for the ensemble. Validation, never the test set, determines ensemble weights.

## 1:05–1:20 — Ensemble and deep learning

The one-day ensemble reduces temperature RMSE 20.1 percent against persistence, although Histogram Gradient Boosting is slightly better. On a separate 3,596-sequence population, the compact LSTM records 2.490 degrees RMSE versus 2.789 for matched persistence: a 10.7 percent reduction.

## 1:20–1:40 — Advanced research

Advanced analysis covers seasonal structure, environmental associations, PM2.5 geography, SHAP and permutation importance, spatial patterns, and split-conformal forecast intervals. These tools explain model behavior and uncertainty; they do not prove causality. The roughly 29-month dataset supports weather and seasonal analysis, not long-term climate-change attribution or operational warning services.

## 1:40–1:52 — Source and deliverables

The public repository contains the tested Python pipeline, model training and evaluation modules, fourteen executed notebooks, the fourteen-page report, the twenty-slide presentation, reviewer artifacts, and a successful cross-platform GitHub Actions run.

## 1:52–1:58 — Closing

SkySense Climate Intelligence. Md. Minhajul Islam. Reproducible evidence for the PM Accelerator Basic and Advanced Data Science Assessment.
