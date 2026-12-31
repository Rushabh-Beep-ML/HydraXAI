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

## Phase 4 Verified Empirical Results, Grounded XAI & Threats to Validity

### 1. Leakage-Free Baselines, Calibration & Fold Variance
All reported metrics exclude tautological target-derived columns (`percentile`, `anomaly_*`, `observed_*`) and identifier fields (`event_id`). The earlier `percentile >= 90` run (`ROC-AUC = 1.000`) is retained strictly as a leakage negative control.

| Task / Scope | Model | OOF ROC-AUC | OOF PR-AUC | OOF Brier | 5-Bin ECE | Fold Mean ? SD (ROC-AUC) | Fold Mean ? SD (Brier) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Catalog LOGO (`process_code_FF_vs_other`, n=120) | LightGBM | 0.9587 | 0.9937 | 0.0414 | 0.0411 | 0.9000 ? 0.1732 (3/12 mixed folds) | 0.0276 ? 0.0955 (12 folds) |
| Catalog LOGO (`process_code_FF_vs_other`, n=120) | Logistic Reg. | 0.7587 | 0.9581 | 0.1282 | 0.0847 | 0.7000 ? 0.2646 (3/12 mixed folds) | 0.0798 ? 0.1361 (12 folds) |
| SAR QA-Clean 5-Block CV (100k px, full terrain) | LightGBM | 0.9132 | 0.8468 | 0.0787 | 0.0192 | 0.8982 ? 0.0573 (5 blocks) | 0.0785 ? 0.0178 (5 blocks) |
| SAR QA-Clean 5-Block CV (100k px, full terrain) | Logistic Reg. | 0.8981 | 0.8517 | 0.0758 | 0.0131 | 0.8776 ? 0.0888 (5 blocks) | 0.0757 ? 0.0172 (5 blocks) |
| SAR QA-Clean 5-Block CV (100k px, `elev_m` only) | LightGBM | 0.6365 | 0.4109 | 0.1850 | ? | ? | ? |
| SAR QA-Clean 5-Block CV (100k px, `elev_m` only) | Logistic Reg. | 0.3424 | 0.2055 | 0.2031 | 0.1774 | ? | ? |

### 2. Grounded TreeSHAP & Cross-Fold Rank Stability
* **Event-Process LOGO Model (`mean Spearman ? = 0.8061`, `min = 0.6000` across 66 fold pairs):** Global attribution is led by `antecedent_3d_mm` (`mean |SHAP| = 2.418 ? 0.994`) and `antecedent_15d_mm` (`0.856 ? 0.678`), with minimal contribution from `rain_event_day_mm` (`0.041`), `antecedent_7d_mm` (`0.007`), and `reference_median_mm` (`0.001`).
* **QA-Clean SAR Spatial-Block Model (`mean Spearman ? = 0.8000`, `min = 0.6000` across 10 fold pairs):** Attribution is dominated by `slope_deg` (`0.985 ? 0.476`) and `local_slope_wetness_proxy` (`0.882 ? 0.271`), ahead of `elev_m` (`0.360 ? 0.078`) and `elev_norm` (`0.337 ? 0.067`). Because a linear Logistic Regression baseline matches or exceeds LightGBM on PR-AUC (`0.852` vs `0.847`) and Brier (`0.076` vs `0.079`), high spatial-block separability is largely driven by a monotonic slope boundary rather than complex non-linear hydrological interactions.

### 3. Threats to Validity & Scope Boundaries
1. **Upstream Slope-Mask Circularity & Single-Event Scope:** Although local Sentinel-1 descending layover/shadow masking (removing 2.76% of positives) and JRC Global Surface Water v1.5 filtering (`occurrence_70E_40N_v1_5_2024.tif`, removing 0.12%) were applied (`single_event_sar_qa_audited = true`), the source July 2023 GEE SAR mask applied slope filtering upstream. Consequently, `independent_inundation_polygon_verified` remains `false`, and full-terrain SAR metrics are diagnostic rather than proof of multi-storm generalization.
2. **Terrain Shadow, Coarse Rainfall & Gauge Sparsity:** Steep Himalayan relief induces radar occlusion and orographic rainfall gradients poorly resolved by 0.05? CHIRPS v3.0 grids; sparse public river-gauge telemetry prevents basin-wide discharge calibration.
3. **Hydrological Conditioning & Boundary Scope:** `local_slope_wetness_proxy` is a local slope transform rather than a full flow-accumulation TWI or HAND derivative; `data/raw/kullu_catchment.geojson` (468 B, 1 feature) represents a corridor bounding box while outlet terrain sampling uses 58 HydroBASINS Level 12 pour points.
4. **Associative, Non-Causal XAI:** TreeSHAP attributions quantify conditional model-feature associations within the sampled training distribution and must not be interpreted as causal physical flood-trigger mechanisms.

*Audit artifact SHA-256 (`outputs/phase4_xai_audit/phase4_xai_baselines_audit.json`): `93c3029457032589708d1e78bfc2397e4d7da971538a3adac9e527cd0514dbb5`*
