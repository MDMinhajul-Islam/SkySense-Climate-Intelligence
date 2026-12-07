# Data dictionary

Generated from the verified 2026-12-08 research run. Numerical claims trace to artifacts under `reports/`.

The raw snapshot contains 41 fields. `last_updated` is the required API update timestamp; derived `date` is its normalized calendar date and `location_id` combines country, location label and coordinates. SI-unit analysis fields include `temperature_celsius`, `wind_kph`, `pressure_mb`, `precip_mm`, `visibility_km`, pollutant concentrations, and coordinates. Imperial duplicates remain in raw data but are excluded from model features. See `reports/tables/dataset_summary.csv` for types, cardinalities and missingness.
