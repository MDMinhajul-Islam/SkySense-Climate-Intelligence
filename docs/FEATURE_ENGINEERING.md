# Feature engineering

Generated from the verified 2026-12-08 research run. Numerical claims trace to artifacts under `reports/`.

Features include exact 1, 2, 3, 7, 14 and 30 calendar-day lags; shifted 3, 7, 14 and 30-day rolling means and standard deviations; cyclic day-of-year and month terms; and coordinates. Joins use `location_id` plus calendar date, so an absent day yields a missing lag instead of silently using the previous row. Feature manifests are versioned in `experiments/feature_manifest.json`.
