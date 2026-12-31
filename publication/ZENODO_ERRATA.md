# Zenodo / External Record Errata & Version Pointer

- **Current Reference State:** `main` @ `d4e3915` (`https://github.com/Rushabh-Beep-ML/HydraXAI`)
- **Superseded Prototype Notice:** Earlier prototype artifacts (including synthetic tabular rows, proxy spatial-CV metrics, and unverified classification/SHAP claims archived under `archive/prototype/`) are withdrawn from empirical use.
- **Active Scope & Caveats:**
  - Study area: Kullu–Manali (`76.9°E–77.6°E`, `31.6°N–32.6°N`) aligned to `EPSG:32643`; `outputs/terrain_qa/dem_qa.json` reflects the unmasked `kullu_manali_dem_32643.tif` (`0.0 m` min), while `kullu_manali_dem_32643_masked.tif` (`<= 0 m` masked to `NaN`) is the conditioned reference.
  - Boundaries: Clipped HydroBASINS Level 12 polygons; Voronoi outlet proxies in `outputs/basin_proxy_qa/` (58 pour points) are provisional QA aids only.
  - Labels: `MCDWD_L3` (`kullu_flood_labels_mcdwd.hdf` + provenance sidecar) serves as Phase 3 gate/provenance evidence, not verified binary ground truth.
  - Cohorts: Reporting remains bounded to pre-registered `ALL_24`, `FF_ONLY`, and `FF_NO_U` summaries.
- **Archived Release DOI (`v0.3.0-phase3-qa`):** `10.5281/zenodo.25765557` (https://doi.org/10.5281/zenodo.25765557)

## Phase 4 PoC Audit Note (`phase4-empirical-poc`)
- **Status:** Feasibility/sensitivity run only; no independent binary flood ground truth (`MCDWD_L3` remains gate-only).
- **Leakage Warning:** `phase4_poc_metrics.json` (`ROC-AUC=1.0`, `PR-AUC=1.0`, `Brier=0.000225`) exhibits tautological target leakage from `percentile` and must NOT be cited as flood-prediction skill.
- **Hydrology Caveat:** `whitebox`, `pysheds`, and `richdem` were absent in `.venv`; `twi_slope_proxy_poc.tif` is a slope-based proxy, not D8/TCA wetness.

## Leakage-Free Sensitivity Control (`outputs/phase4_leakage_free`)
- **Scope:** Sensitivity control only (`target_proxy = antecedent_30d_mm >= median`; no verified binary flood ground truth; `MCDWD_L3` remains gate-only).
- **Metrics (12 LOGO folds, n=120):** LightGBM `ROC-AUC = 0.701`, `PR-AUC = 0.657`, `Brier = 0.263` vs. prior baseline `Brier = 0.250` (ranking signal without calibration gain over prior).
- **Feature Audit Note:** `event_id` appeared in the 6-feature control matrix (#3 by mean |SHAP|) and should be excluded in any final ablation; basin-level terrain summaries were constant/excluded in this run.

## External SAR Candidate Spatial-Block Evaluation (`d486203` + `sar_spatial_block_cv.json`)
- **Source:** `Flood_Mask_kullu_2023_10m-2.tif` (Sentinel-1 IW GRDH DESCENDING, 2023-06-25 to 2023-07-19), aligned to `EPSG:32643` DEM grid with ~300 m anti-leakage buffer (`27,639` pos / `5,432,183` neg / `4,840,608` ignored).
- **5-Block Spatial CV (100k stratified sample):** `ROC-AUC = 0.904`, `PR-AUC = 0.826`, `F1@0.5 = 0.758`, `IoU@0.5 = 0.611`, `Brier = 0.086` vs. `prior_brier = 0.188`.
- **Provenance Guardrail:** `independent_inundation_polygon_verified` remains `false` pending layover/shadow QA; upstream GEE mask included slope and permanent-water filtering, so `slope_deg`/`twi_proxy` metrics are diagnostic.

- **QA-Audited SAR Mask (`sar_labels_32643_qa_clean.tif`, JRC `occurrence_70E_40N_v1_5_2024.tif` + local S1 DESCENDING layover/shadow):** Removed 764 (2.76%) layover/shadow and 33 (0.12%) JRC permanent-water positives (`26,845` clean pos / `5,099,878` clean neg). QA-clean 5-block CV: full terrain `ROC-AUC = 0.914`, `PR-AUC = 0.849`, `F1 = 0.782`, `IoU = 0.643`, `Brier = 0.078`; slope-free (`elev_m` only) `ROC-AUC = 0.637`, `PR-AUC = 0.411`, `Brier = 0.185` vs. prior `0.188`. `single_event_sar_qa_audited = true`; `independent_inundation_polygon_verified` remains `false` pending multi-event/agency polygons.

- **Baselines, Fold Variance & Grounded TreeSHAP Audit (`phase4_xai_baselines_audit.json`, SHA-256 `93c3029457032589...`):** Catalog LOGO LGBM (`ROC-AUC 0.959`, `Brier 0.041`, `SHAP ? = 0.806`) beats Logistic (`0.759`, `0.128`); QA-clean SAR 5-block Logistic (`PR-AUC 0.852`, `Brier 0.076`, `ECE 0.013`) matches/beats LGBM (`0.847`, `0.079`, `0.019`, `SHAP ? = 0.800`), corroborating monotonic slope-boundary dominance. `twi_proxy` renamed to `local_slope_wetness_proxy`; `kullu_catchment.geojson` verified as 468 B corridor bbox.

- **Phase 5 Hydrological Conditioning (`phase5_hand_cv_xai.json`, SHA-256 `62314c4f3f24f382...`):** Computed WhiteboxTools Wang & Liu + D8 `hand_m` (median `13.89 m` flooded vs `336.36 m` negative) and `twi_true` (`6.84` vs `5.48`). Zero-slope `hand_m` alone achieved `ROC-AUC = 0.871`, `PR-AUC = 0.766`, `Brier = 0.101`, `ECE = 0.006` (LGBM) vs `0.839`/`0.618`/`0.133` (Logistic); `hand_m + twi_true + elev_m` reached `0.895` with invariant TreeSHAP (`? = 1.000`); adding `slope_deg` reached `0.937` (`IoU = 0.704`), separating floodplain physics from `+0.042` slope-mask lift.
