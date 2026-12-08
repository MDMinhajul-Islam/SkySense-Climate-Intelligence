# SkySense demonstration narration

Duration target: 118 seconds. The voiced edition uses a clearly disclosed synthetic Windows text-to-speech voice; it does not imitate Md. Minhajul Islam or any other person.

## 0:00–0:08 — Introduction

SkySense Climate Intelligence, developed by Md. Minhajul Islam, is a reproducible global weather forecasting study for the PM Accelerator assessment.

## 0:08–0:25 — Dataset and preprocessing

The verified snapshot contains 170,928 observations, 41 features, 490 coordinate locations, and 211 country or territory labels. Records are ordered by last-updated time. The pipeline consolidates repeated intraday snapshots, flags physical-range violations, and uses chronological train, validation, and test windows to prevent leakage.

## 0:25–0:40 — Advanced exploration

Exploration separates temperature and precipitation distributions, tracks reporting coverage beside historical trends, and examines correlations without causal claims. Isolation Forest and multi-method anomaly flags support review, while geographic maps show the sampled global footprint rather than interpolated national conditions.

## 0:40–1:05 — Forecasting models

Forecast benchmarks compare persistence, rolling and statistical baselines with Ridge, Random Forest, Histogram Gradient Boosting, and a validation-weighted ensemble. Temperature and precipitation use separate axes. The earlier per-model temperature ensemble scores are 2.656, 2.758, and 2.798 degrees at one, three, and seven days. Each model uses its available predictions. Ensemble weights come from validation.

## 1:05–1:20 — Ensemble and deep learning

On 11,167 shared one-day temperature test rows, the ensemble cuts persistence RMSE by 20.3 percent. Histogram Gradient Boosting still leads. On a separate 3,596-sequence population, the LSTM improves on matched persistence by 10.7 percent.

## 1:20–1:40 — Advanced research

Advanced analysis covers seasonal structure, environmental associations, PM2.5 geography, SHAP and permutation importance, spatial patterns, and split-conformal forecast intervals. These tools explain model behavior and uncertainty; they do not prove causality. The roughly 29-month dataset supports weather and seasonal analysis, not long-term climate-change attribution or operational warning services.

## 1:40–1:52 — Source code walkthrough

The cleaning code parses the update timestamp and keeps one snapshot per location and date. Calendar joins align lags. Validation error sets the ensemble weights.

## 1:52–1:58 — Closing

SkySense Climate Intelligence. Md. Minhajul Islam. Reproducible evidence for the PM Accelerator Basic and Advanced Data Science Assessment.
