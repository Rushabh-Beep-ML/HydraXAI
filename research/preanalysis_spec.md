# HydraXAI Pre-Analysis Specification (Kullu-Manali)

- **Date:** 2026-12-29
- **Branch / Base:** `main` (merged PR #2 from `research-continuation`, `cdd06d2`)
- **Study Area:** Kullu and Manali subdistricts, Himachal Pradesh (14 Kullu, 10 Manali)
- **Rainfall Source & Baseline:** CHIRPS v3.0 (`https://data.source.coop/wfp/chirps-rnl-daily`), reference window 1991–2020, `half_window_days: 7`, `reference_status: {'ok': 43152}`, `percentiles_missing: 0`
- **Event Inventory:** 24 exact-date events (`data/raw/events_exact_date.csv`), 19 unique dates, 23 unique coordinates; processes `FF: 21`, `RF: 2`, `FU: 1`; positional accuracy `S: 16`, `G: 7`, `U: 1`
- **Primary & Sensitivity Cohorts:**
  - `ALL_24` (primary descriptive cohort; 19 unique dates)
  - `FF_ONLY` (flash-flood sensitivity cohort)
  - `FF_NO_U` (flash-flood excluding `U` positional accuracy; 20 events, 17 unique dates)
- **Windows & Summary Metrics:** `event_day`, `antecedent_15d`, `antecedent_30d`; non-parametric medians and IQRs (`anomaly_mm`, `percentile`) relative to same-location calendar-window baseline
- **Clustering Caveat:** CHIRPS 0.05° (~5 km) cells and shared dates introduce overlap; same-date grouping is tracked separately from coordinate deduplication
- **Fail-Closed Gate:** `BLOCKED` — supervised flood/no-flood classification, LightGBM training, and AUC/F1/SHAP hazard claims remain locked until independent flood-inundation ground-truth labels and aligned `EPSG:32644` DEM/catchment layers are verified