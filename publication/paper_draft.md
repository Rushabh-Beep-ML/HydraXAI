# HydraXAI: A Fail-Closed Empirical Benchmark and Explainability Audit for Himalayan Flash-Flood Modeling in the Kullu?Manali Corridor

**Repository Branch:** `phase4-empirical-poc` (`f890275`) | **Historical Baseline DOI:** `10.5281/zenodo.25765557` (`v0.3.0-phase3-qa`)  
**Verification Gates:** `single_event_sar_qa_audited = true` | `independent_inundation_polygon_verified = false`

---

## Abstract
Machine learning and explainable AI (XAI) models applied to Himalayan flash-flood mapping frequently report near-perfect discrimination without auditing target leakage, radar terrain occlusion, or upstream label-filtering circularity. We present **HydraXAI**, a fail-closed empirical benchmark and methodological audit over the Kullu?Manali (Beas River) corridor (`EPSG:32643`, `76.9?E?77.6?E`, `31.6?N?32.6?N`). Separating event-catalog records (`n = 120` CHIRPS v3.0 event-window rows across 12 yearly Leave-One-Group-Out folds) from pixel-level inundation labels, we first document a tautological rainfall-threshold negative control (`percentile >= 90`, `ROC-AUC = 1.000`) and a leakage-free event-process control (`process_code_FF_vs_other`), where LightGBM (`OOF ROC-AUC = 0.959`, `Brier = 0.041`) outperforms Logistic Regression (`0.759`, `0.128`) with stable TreeSHAP attributions (`mean Spearman ? = 0.806`, led by `antecedent_3d_mm`). For spatial inundation auditing, we align an external July 2023 Sentinel-1 SAR candidate (`Flood_Mask_kullu_2023_10m-2.tif`) to the conditioned `EPSG:32643` Copernicus DEM with a ~300 m anti-leakage buffer and apply local Sentinel-1 descending layover/shadow masking (removing `2.76%` of positives) plus JRC Global Surface Water v1.5 permanent-water filtering (`occurrence_70E_40N_v1_5_2024.tif`, removing `0.12%`), yielding `26,845` clean positive and `5,099,878` buffered negative pixels. In 5-block spatial cross-validation (`100,000` finite pixels), a linear Logistic Regression baseline (`PR-AUC = 0.852`, `Brier = 0.076`, `ECE = 0.013`) matches or exceeds LightGBM (`ROC-AUC = 0.913`, `PR-AUC = 0.847`, `Brier = 0.079`, `ECE = 0.019`). Grounded TreeSHAP (`mean ? = 0.800`) and a slope-free ablation (`elev_m` only: LightGBM `ROC-AUC = 0.637`, `Brier = 0.185`; Logistic Regression `ROC-AUC = 0.342`, `Brier = 0.203`) demonstrate that high spatial-block separability is largely driven by a monotonic slope boundary partially confounded by upstream GEE slope filtering. HydraXAI establishes a reproducible, fail-closed audit protocol while explicitly gating multi-event operational claims (`independent_inundation_polygon_verified = false`).

---

## 1. Introduction
Steep Himalayan river corridors such as Kullu?Manali present acute challenges for data-driven flash-flood mapping: severe topographic relief induces Sentinel-1 radar layover and shadow, coarse satellite precipitation grids (0.05? CHIRPS) smooth orographic extremes, and public river-gauge telemetry is sparse. In such data-scarce mountain basins, standard ML pipelines often conflate three distinct failure modes with genuine hydrological skill: (1) target-derived feature leakage, (2) mixing event-catalog coordinates with pixel-level non-flood negatives, and (3) training terrain classifiers on third-party Google Earth Engine (GEE) SAR flood masks that already applied slope thresholding upstream.

Rather than claiming an operational multi-storm forecasting system from a single event, this chapter frames **HydraXAI** as a **fail-closed empirical benchmark and XAI audit**. All prior synthetic prototype artifacts are sequestered under `archive/prototype/` and superseded via `publication/ZENODO_ERRATA.md`. Our contribution is threefold:
1. A strict provenance and QA gate separating coarse MODIS audit granules (`MCDWD_L3`, gate-only), event-level rainfall catalogs, and QA-cleaned pixel-level SAR candidates.
2. Paired non-ML/linear baselines, fold-level variance, and 5-bin calibration (ECE) across both event-process LOGO and spatial-block CV.
3. Grounded, cross-fold-stable TreeSHAP attribution paired with a slope-free ablation that empirically quantifies upstream GEE slope-mask circularity.

---

## 2. Study Area, Data Provenance & Fail-Closed QA Protocol

### 2.1 Corridor Conditioning & Spatial Boundaries
* **Analytical Grid:** Copernicus GLO-30 DEM reprojected to `EPSG:32643` (`outputs/terrain_phase4/dem_32643_conditioned_poc.tif`), with bilinear warp zero-fill artifacts (`<= 0 m`) masked to `NaN`.
* **Boundary & Outlet Scope:** `data/raw/kullu_catchment.geojson` (`468 B`, 1 feature) serves explicitly as the corridor bounding box; outlet-level terrain checks sample 58 HydroBASINS Level 12 pour points landing on valid non-zero elevation cells.
* **Terrain Features:** `elev_m`, normalized elevation (`elev_norm`), `slope_deg`, and `local_slope_wetness_proxy` (explicitly renamed from `twi_proxy` to reflect a local slope transform rather than full flow-accumulation TWI or HAND).

### 2.2 External SAR Candidate & Local QA Gate
Public disaster portals (Copernicus EMS Rapid Mapping and ISRO Bhuvan Disaster Services) yielded no exportable multi-event Kullu?Manali inundation polygons. We therefore audited an external July 2023 Sentinel-1 IW GRDH DESCENDING candidate (`Flood_Mask_kullu_2023_10m-2.tif`, aligned to `EPSG:32643` with a ~300 m exclusion buffer around positives to prevent same-storm spillover). Local QA applied:
1. **Sentinel-1 DESCENDING radar geometry masking** (incidence `37.8?`, look azimuth `282.0?`, active layover + active/passive shadow), removing **764** (`2.76%`) positive pixels.
2. **JRC Global Surface Water v1.5 permanent-water filtering** (`occurrence_70E_40N_v1_5_2024.tif`, `occurrence >= 80%`, SHA-256 verified), removing **33** (`0.12%`) positive pixels.

This produced **26,845** clean positive pixels and **5,099,878** buffered negative pixels (`sar_labels_32643_qa_clean.tif`), flipping `single_event_sar_qa_audited` to `true` while retaining `independent_inundation_polygon_verified = false` due to single-event scope and upstream GEE slope filtering.

![Figure 1: Kullu?Manali DEM, 6x6 spatial-CV grid, and QA-clean vs. QA-removed July 2023 SAR flood pixels.](figures/fig1_corridor_qa_blocks.png)
*Figure 1. Conditioned `EPSG:32643` DEM, 6?6 spatial cross-validation block partition, and July 2023 Sentinel-1 SAR inundation candidate showing QA-clean positives (`n = 26,845`) versus pixels removed by local layover/shadow (`2.76%`) and JRC permanent-water (`0.12%`) auditing.*

---

## 3. Experimental Design & Empirical Results

### 3.1 Leakage-Free Baselines, Calibration & Fold Variance
All active models exclude tautological target-derived fields (`percentile`, `anomaly_*`, `observed_*`) and identifiers (`event_id`). The earlier `percentile >= 90` run (`ROC-AUC = 1.000`) is retained strictly as a leakage negative control.

| Task / Scope | Model | OOF ROC-AUC | OOF PR-AUC | OOF Brier | 5-Bin ECE | Fold Mean ? SD (ROC-AUC) | Fold Mean ? SD (Brier) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Leakage Negative Control (`percentile >= 90`) | LightGBM | 1.0000 | ? | ? | ? | ? | ? |
| Catalog LOGO (`process_code_FF_vs_other`, `n=120`) | LightGBM | **0.9587** | **0.9937** | **0.0414** | **0.0411** | `0.9000 ? 0.1732` (3/12 mixed folds) | `0.0276 ? 0.0955` (12 folds) |
| Catalog LOGO (`process_code_FF_vs_other`, `n=120`) | Logistic Reg. | 0.7587 | 0.9581 | 0.1282 | 0.0847 | `0.7000 ? 0.2646` (3/12 mixed folds) | `0.0798 ? 0.1361` (12 folds) |
| SAR QA-Clean 5-Block CV (100k px, full terrain) | LightGBM | **0.9132** | 0.8468 | 0.0787 | 0.0192 | `0.8982 ? 0.0573` (5 blocks) | `0.0785 ? 0.0178` (5 blocks) |
| SAR QA-Clean 5-Block CV (100k px, full terrain) | Logistic Reg. | 0.8981 | **0.8517** | **0.0758** | **0.0131** | `0.8776 ? 0.0888` (5 blocks) | `0.0757 ? 0.0172` (5 blocks) |
| SAR QA-Clean 5-Block CV (100k px, `elev_m` only) | LightGBM | 0.6365 | 0.4109 | 0.1850 | ? | ? | ? |
| SAR QA-Clean 5-Block CV (100k px, `elev_m` only) | Logistic Reg. | 0.3424 | 0.2055 | 0.2031 | 0.1774 | ? | ? |

Key empirical takeaways:
* **Event-process separability vs. sample sparsity:** On `process_code_FF_vs_other` (`105/120` positives), LightGBM clearly outperforms linear Logistic Regression, but only 3 of 12 yearly folds contain both classes (`ROC-AUC = 0.900 ? 0.173`), restricting this run to a secondary event-process control.
* **Linear parity on QA-clean SAR:** Across 5 spatial blocks (`100,000` finite pixels), Logistic Regression matches or exceeds LightGBM on `PR-AUC` (`0.852` vs `0.847`), `Brier` (`0.076` vs `0.079`), `ECE` (`0.013` vs `0.019`), and fold-mean `IoU@0.5` (`0.598 ? 0.156` vs `0.582 ? 0.172`).
* **Quantifying slope-mask circularity:** Removing slope-derived predictors (`elev_m` only) drops LightGBM `ROC-AUC` by `0.277` (`0.913 -> 0.637`, `Brier = 0.185` vs prior `0.188`), while linear Logistic Regression collapses (`ROC-AUC = 0.342`, `Brier = 0.203`) because flooded valley floors span a steep elevation gradient along the Beas corridor.

![Figure 2: 5-block spatial CV ROC, Precision-Recall, and 5-bin calibration reliability curves.](figures/fig2_models_calibration.png)
*Figure 2. Out-of-fold ROC (A), Precision?Recall (B), and 5-bin calibration reliability curves (C) on the QA-clean July 2023 Kullu SAR benchmark (`100,000` finite pixels, 5 spatial blocks), illustrating linear-vs-nonlinear parity on full terrain and performance collapse under the slope-free ablation.*

---

## 4. Grounded XAI & Cross-Fold Stability
TreeSHAP attributions were computed strictly on out-of-fold validation sets across all folds and evaluated for pairwise Spearman rank stability ($ar{ho}$):
* **Event-Process LOGO (`mean ? = 0.806`, `min ? = 0.600`, 66 fold pairs):** Driven by `antecedent_3d_mm` (`2.418 ? 0.994`) and `antecedent_15d_mm` (`0.856 ? 0.678`), with negligible attribution to `rain_event_day_mm` (`0.041`), `antecedent_7d_mm` (`0.007`), and `reference_median_mm` (`0.001`).
* **QA-Clean SAR 5-Block (`mean ? = 0.800`, `min ? = 0.600`, 10 fold pairs):** Dominated by `slope_deg` (`0.985 ? 0.476`) and `local_slope_wetness_proxy` (`0.882 ? 0.271`), ahead of `elev_m` (`0.360 ? 0.078`) and `elev_norm` (`0.337 ? 0.067`). Paired with Logistic Regression parity, this confirms that attribution reflects a monotonic slope boundary rather than complex non-linear hydrology.

![Figure 3: Grounded TreeSHAP global attribution and cross-fold Spearman rank stability.](figures/fig3_grounded_xai_stability.png)
*Figure 3. Mean |SHAP| ? SD across folds and pairwise Spearman rank stability ($ar{ho}$) for the 12-fold event-process control (A) and 5-block QA-clean SAR model (B). Orange bars denote slope-derived features subject to upstream GEE slope-filtering circularity.*

---

## 5. Threats to Validity & Future Work
1. **Upstream Slope-Mask Circularity & Single-Event Scope:** Because the July 2023 GEE SAR mask applied slope thresholding upstream, `independent_inundation_polygon_verified` remains `false`. Full-terrain SAR metrics are diagnostic rather than proof of multi-storm generalization.
2. **Terrain Occlusion, Coarse Rainfall & Gauge Sparsity:** Mountain radar geometry, 0.05? CHIRPS smoothing over steep topography, and sparse public discharge gauges constrain physical hydrological calibration.
3. **Hydrological Conditioning Scope:** `local_slope_wetness_proxy` is a local slope transform rather than full flow-accumulation TWI or Height Above Nearest Drainage (HAND), and `kullu_catchment.geojson` (`468 B`) is a corridor bounding box rather than clipped Level 12 sub-basin polygons.
4. **Associative, Non-Causal XAI:** TreeSHAP reflects conditional feature-prediction associations within the sampled data and cannot be interpreted as causal physical flood triggers.

**Next-Chapter Roadmap:** Future thesis work will decouple valley-floor geomorphology from raw slope using **HAND (Height Above Nearest Drainage)** and true flow-accumulation conditioning, and incorporate a second independent storm/basin or agency-verified discharge inventory before promoting `independent_inundation_polygon_verified` to `true`.

---

## 6. Conclusion
HydraXAI demonstrates that rigorous fail-closed auditing?combining leakage controls, radar layover/shadow and JRC permanent-water QA, simple linear baselines, calibration checks, and cross-fold TreeSHAP stability?exposes hidden circularity that headline AUC metrics obscure. By freezing all artifacts, environment dependencies (`requirements_phase4_freeze.txt`), and SHA-256 manifests on `phase4-empirical-poc`, this chapter provides a transparent, reproducible benchmark for subsequent Himalayan flash-flood modeling.
