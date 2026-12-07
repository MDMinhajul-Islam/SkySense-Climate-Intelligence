# Data cleaning

Generated from the verified 2026-12-08 research run. Numerical claims trace to artifacts under `reports/`.

The pipeline parses both timestamps, validates coordinates and physical measurement ranges, removes exact duplicates, retains the latest location snapshot for each calendar date, replaces non-finite values, normalizes location labels, and maps continents. It produced 170,511 daily snapshots from 170,928 raw rows. It set 19 confirmed physical-range violations to missing. It never imputes targets used in evaluation.
