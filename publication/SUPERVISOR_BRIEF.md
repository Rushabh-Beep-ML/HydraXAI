# PhD Supervisor Review Brief: HydraXAI (Phase 4 Empirical Audit)

**Branch:** `phase4-empirical-poc` (`f890275`) | **Tests:** `9 passed` (`pytest`) | **Historical Zenodo DOI:** `10.5281/zenodo.25765557` (untouched)

## 1. Proposed Chapter Positioning
Position this study as a **Methodological Audit & Single-Event Empirical Benchmark Chapter** rather than a multi-storm operational forecasting claim. Public portals (Copernicus EMS, ISRO Bhuvan) lacked exportable Kullu?Manali inundation polygons, so `independent_inundation_polygon_verified` is intentionally kept `false`, while `single_event_sar_qa_audited` is `true`.

## 2. Core Verified Findings (All Artifacts Hashed)
* **Leakage Audit:** Documented tautological `percentile >= 90` (`ROC-AUC = 1.000`) strictly as a negative control.
* **Event-Process Control (12 LOGO folds, `n = 120`):** LightGBM (`ROC-AUC = 0.959`, `Brier = 0.041`, TreeSHAP $\bar{\rho} = 0.806$) outperforms Logistic Regression (`0.759`, `0.128`), with explicit caveat that only 3/12 yearly folds contain both classes (`0.900 ? 0.173`).
* **SAR QA Audit (July 2023 Kullu Sentinel-1):** Local DESCENDING layover/shadow masking removed `2.76%` (`764` px) and JRC GSW v1.5 (`occurrence_70E_40N_v1_5_2024.tif`) removed `0.12%` (`33` px), yielding `26,845` clean positives and `5,099,878` ~300 m-buffered negatives.
* **Circularity Discovery (5-Block Spatial CV, 100k finite px):** Linear Logistic Regression (`PR-AUC = 0.852`, `Brier = 0.076`, `ECE = 0.013`) matches/beats LightGBM (`ROC-AUC = 0.913`, `PR-AUC = 0.847`, `Brier = 0.079`, `ECE = 0.019`). TreeSHAP ($\bar{\rho} = 0.800$) and the `elev_m`-only ablation (`ROC-AUC = 0.637` LGBM / `0.342` Logistic) quantify how upstream GEE slope filtering dominates full-terrain separability.

## 3. Deliverables Ready for Inspection
* Unified manuscript draft: `publication/paper_draft.md`
* 300-DPI figures + SHA-256 manifest: `publication/figures/fig1_corridor_qa_blocks.png`, `fig2_models_calibration.png`, `fig3_grounded_xai_stability.png`
* Environment & provenance: `requirements_phase4_freeze.txt`, `data/reference/flood_reference_registry.json`, `publication/ZENODO_ERRATA.md`

## 4. Two Decisions Requested from Supervisor
1. **Merge & Zenodo Release:** Approve merging `phase4-empirical-poc` -> `main` and minting the next versioned Zenodo DOI with `independent_inundation_polygon_verified = false`.
2. **Next Chapter Scope:** Confirm deferring **HAND / flow-accumulation conditioning** and a **second independent storm or basin** to the next thesis chapter.
