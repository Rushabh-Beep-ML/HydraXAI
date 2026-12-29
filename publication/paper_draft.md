# HydraXAI (Kullu–Manali): Rainfall Anomaly Audit and Fail-Closed Readiness Report

**Status:** Pre-Phase-3 audit draft (no supervised flood-prediction, AUC/F1, or SHAP hazard claims).  
**Repository State:** `main` @ `f477c37` (post-Phase-3 gate staging, CRS alignment, DEM zero-fill masking, and HydroBASINS Level 12 swap).

## 1. Scope and Integrity Posture
Earlier prototype artifacts—including a synthetic 11,400-row table, proxy spatial-CV metrics, and unverified classification/SHAP claims—have been archived under `archive/prototype/` and withdrawn from empirical use. Active empirical scope is restricted to the **Kullu (14) and Manali (10)** subdistricts of Himachal Pradesh.

## 2. Data and Rainfall Anomaly QA
- **Inventory:** 24 exact-date events (`data/raw/events_exact_date.csv`), 19 unique dates, 23 unique coordinates; processes `FF: 21`, `RF: 2`, `FU: 1`; positional accuracy `S: 16`, `G: 7`, `U: 1`.
- **CHIRPS v3.0 Extraction & Baseline:** Reference window 1991–2020 (`half_window_days: 7`), 4,899 scanned dates after transient GDAL/HTTP tile recovery, `reference_status: {'ok': 43152}`, `0` missing percentiles, and `0` NAs across 120 event-window rows.
- **Test Suite:** `python -m pytest -q` passes (`9 passed`).

## 3. Descriptive Event-Window Comparison (Pre-Registered Cohorts)
Because there are no observed negative labels and CHIRPS cells (~0.05°, ~5 km) overlap across nearby events, supervised binary flood classification is not currently defensible.

| Window | `ALL_24` Median Anomaly (mm) | `ALL_24` Median Percentile | `FF_NO_U` Median Anomaly (mm) | `FF_NO_U` Median Percentile |
|---|---:|---:|---:|---:|
| `event_day` | +6.43 | 76.55 | +2.21 | 71.03 |
| `antecedent_15d` | +24.76 | 71.15 | +10.83 | 63.33 |
| `antecedent_30d` | +7.71 | 58.39 | +2.31 | 54.83 |

## 4. Fail-Closed Phase 3 Gate (`READY` for manual QA & label audit)
Phase 3 LightGBM training, spatial-CV benchmarking, and TreeSHAP attribution remain locked until:
1. Verified Kullu–Manali catchment boundaries and Copernicus DEM GLO-30 tiles aligned to `EPSG:32643` (`kullu_manali_dem_32643_masked.tif`) pass `experiments/src/terrain_qa.py`.
2. An independent, auditable flood-event or inundation ground-truth label set is registered and verified.
## Data Readiness, CRS Alignment & Scope Caveats (Phase 3 Checkpoint)
- **DEM & CRS:** Copernicus GLO-30 inputs are aligned to `EPSG:32643` (`kullu_manali_dem_32643_masked.tif`) to match `terrain_qa.py`. Bilinear reprojection zero-fill artifacts (`<= 0 m`) are masked to `NaN` prior to any derivative terrain or TWI analysis.
- **Catchment Boundaries & Outlets:** Basin-level claims are gated on clipped HydroBASINS Level 12 polygons; where a provisional bounding box or Euclidean Voronoi outlet proxy (derived from 58 Level 12 pour points) is used, it is reported strictly as a QA/proxy artifact.
- **Flood Labels (`MCDWD_L3`):** The staged `h25v05` (DOY 190, 2023) granule serves as gate and provenance evidence rather than pixel-level binary ground truth.
- **Pre-Analysis Cohorts:** Comparative reporting remains bounded to the pre-registered `ALL_24`, `FF_ONLY`, and `FF_NO_U` specifications.
