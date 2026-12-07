## Executive summary

This study analyzed 170,928 source observations with 41 fields across 211 country or territory labels and 490 coordinate-level locations. The snapshot covers 2024-05-16 through 2026-10-13. The cleaning pipeline produced 170,511 latest-per-location daily snapshots and removed 417 duplicate intraday records or invalid rows.

The primary evaluation uses chronological target-date partitions. Model selection and ensemble weights use validation data only. The final test window remains untouched until evaluation. The lowest RMSE in the combined benchmark was 1.073 for precip_mm at 1 day(s) using validation_weighted_ensemble. Cross-target RMSE values are not directly comparable because their units differ.

