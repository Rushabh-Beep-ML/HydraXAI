# HydraXAI: A Fail-Closed Hydrological Benchmark and Explainability Audit for Himalayan Flash-Flood Mapping in the Kullu?Manali Corridor

**Release:** `v1.0.0-thesis-final` | **Historical Baseline DOI:** `10.5281/zenodo.25765557` (`v0.3.0-phase3-qa`)  
**Verification Gates:** `single_event_sar_qa_audited = true` | `hydrological_hand_conditioned = true` | `independent_inundation_polygon_verified = false`

---

## Abstract
Machine learning and explainable AI (XAI) models applied to Himalayan flash-flood mapping frequently report near-perfect discrimination without auditing target leakage, radar terrain occlusion, or upstream label-filtering circularity. We present **HydraXAI**, a fail-closed empirical benchmark and hydrological XAI audit over the Kullu?Manali (Beas River) corridor (`EPSG:32643`, `76.9?E?77.6?E`, `31.6?N?32.6?N`). Separating event-catalog records (`n = 120` CHIRPS v3.0 event-window rows across 12 yearly Leave-One-Group-Out folds) from pixel-level inundation labels, we document a tautological rainfall-threshold negative control (`percentile >= 90`, `ROC-AUC = 1.000`) and a leakage-free event-process control (`process_code_FF_vs_other`), where LightGBM (`OOF ROC-AUC = 0.959`, `Brier = 0.041`) outperforms Logistic Regression (`0.759`, `0.128`) with stable TreeSHAP attributions (`mean Spearman ? = 0.806`, led by `antecedent_3d_mm`). For spatial inundation auditing, we align an external July 2023 Sentinel-1 SAR candidate (`Flood_Mask_kullu_2023_10m-2.tif`) to the conditioned `EPSG:32643` Copernicus DEM with a ~300 m anti-leakage buffer and apply local Sentinel-1 descending layover/shadow masking (removing `2.76%` of positives) plus JRC Global Surface Water v1.5 permanent-water filtering (`occurrence_70E_40N_v1_5_2024.tif`, removing `0.12%`). Using WhiteboxTools (Wang & Liu depression filling and D8 flow accumulation at `29.38 m` resolution, `1 km?` stream threshold), we derive true Height Above Nearest Drainage (**HAND**) and flow-accumulation Topographic Wetness Index (**TWI**), confirming a 24? vertical separation between flooded pixels (median HAND `13.89 m`, IQR `3.91?57.15 m`) and buffered hillslopes (`336.36 m`, IQR `165.90?555.81 m`). In 5-block spatial cross-validation (`100,000` finite pixels), replacing raw elevation (`ROC-AUC = 0.637` LGBM / `0.342` Logistic) with zero-slope **HAND** alone recovers **`ROC-AUC = 0.871`**, **`PR-AUC = 0.766`**, **`Brier = 0.101`**, and **`ECE = 0.006`** for LightGBM?decisively beating linear Logistic Regression (`PR-AUC = 0.618`, `Brier = 0.133`, `ECE = 0.080`). Combining `hand_m + twi_true + elev_m` reaches `ROC-AUC = 0.895` (`Brier = 0.099`) with **perfect cross-fold TreeSHAP rank stability (`mean ? = 1.000`, `min ? = 1.000`)** led by `hand_m`. Re-introducing `slope_deg` raises LightGBM to `ROC-AUC = 0.937` (`IoU = 0.704`, `Brier = 0.065`) while shifting top attribution back to `slope_deg`, quantitatively separating physical floodplain geometry (`0.871?0.895`) from residual upstream GEE slope-mask circularity (`+0.042` ROC-AUC).

---

## 1. Introduction
Steep Himalayan river corridors such as Kullu?Manali present severe challenges for data-driven flash-flood mapping: extreme relief induces Sentinel-1 radar layover and shadow, coarse satellite rainfall grids (`0.05?` CHIRPS) smooth orographic gradients, and public discharge gauges are sparse. Standard ML studies routinely conflate three failure modes with hydrological skill: (1) target-derived feature leakage, (2) mixing point event catalogs with pixel-level non-flood negatives, and (3) training slope-dependent classifiers on third-party Google Earth Engine (GEE) SAR flood masks that already applied slope thresholding upstream.

HydraXAI addresses all three via a reproducible, fail-closed benchmark (with legacy synthetic prototypes sequestered in `archive/prototype/` and superseded in `publication/ZENODO_ERRATA.md`). Specifically, we:
1. Enforce strict provenance separation between coarse MODIS audit granules (`MCDWD_L3`, gate-only), event-level rainfall catalogs, and locally QA-audited Sentinel-1 SAR inundation labels.
2. Quantify upstream GEE slope-mask circularity via linear-vs-nonlinear baselines and slope-free ablations.
3. Replace ad-hoc slope proxies with hydrologically conditioned **HAND** and **true D8 flow-accumulation TWI** (`WhiteboxTools`), demonstrating non-circular floodplain skill and invariant (`? = 1.000`) out-of-fold TreeSHAP explanations.

---

## 2. Study Area, Hydrological Conditioning & Fail-Closed QA

### 2.1 Corridor Grid, Local SAR QA & Permanent-Water Filtering
* **Grid & Boundaries:** Copernicus GLO-30 DEM reprojected to `EPSG:32643` (`29.38 m` spacing; warp zero-fills masked). `data/raw/kullu_catchment.geojson` (`468 B`, 1 feature) serves as the corridor bounding box alongside 58 HydroBASINS Level 12 pour points.
* **Local QA Gate:** Because Copernicus EMS and ISRO Bhuvan lacked exportable multi-event Kullu?Manali polygons, we audited an external July 2023 Sentinel-1 IW GRDH DESCENDING mask (`Flood_Mask_kullu_2023_10m-2.tif`) with a ~300 m anti-leakage negative buffer. Local Sentinel-1 DESCENDING geometry masking (`37.8?` incidence, `282.0?` look azimuth) removed **764 (`2.76%`)** occluded positives, and JRC Global Surface Water v1.5 (`occurrence_70E_40N_v1_5_2024.tif`, `>= 80%`) removed **33 (`0.12%`)** permanent-water positives, leaving `26,845` QA-clean positives and `5,099,878` buffered negatives (`single_event_sar_qa_audited = true`; `independent_inundation_polygon_verified = false`).

![Figure 1: Kullu?Manali DEM, 6x6 spatial-CV grid, and QA-clean vs. QA-removed July 2023 SAR flood pixels.](figures/fig1_corridor_qa_blocks.png)
*Figure 1. Conditioned `EPSG:32643` DEM, 6?6 spatial cross-validation block partition, and July 2023 Sentinel-1 SAR candidate showing QA-clean positives (`n = 26,845`) versus pixels removed by local layover/shadow (`2.76%`) and JRC permanent-water (`0.12%`) auditing.*

### 2.2 True Hydrological Conditioning (HAND & D8 Flow-Accumulation TWI)
Using `WhiteboxTools` (Wang & Liu depression filling, D8 flow accumulation, `1 km?` / `1,159`-cell stream extraction), we computed **HAND** (`hand_m_32643.tif`) and **true specific-contributing-area TWI** (`twi_true_32643.tif`) across `26,667` finite flood positives and `5,081,005` finite negatives:
* **HAND separation:** Flood positives exhibit a median HAND of **`13.89 m`** (IQR `3.91?57.15 m`) vs. **`336.36 m`** (IQR `165.90?555.81 m`) on buffered negatives.
* **True TWI separation:** Flood positives show higher median wetness (`6.84` vs. `5.48`).

---

## 3. Experimental Results: Leakage Audit, Circularity Diagnosis & HAND Recovery

All active experiments exclude target-derived leakage columns (`percentile`, `anomaly_*`, `observed_*`) and identifiers (`event_id`). Spatial pixel models are evaluated via 5-block `GroupKFold` on `100,000` finite stratified pixels (`25,000` positives / `75,000` negatives; constant-prior `Brier = 0.1875`).

| Experiment / Feature Set | Model | OOF ROC-AUC | OOF PR-AUC | OOF F1 / IoU | OOF Brier (5-Bin ECE) | Fold ROC Mean ? SD |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| Leakage Negative Control (`percentile >= 90`) | LightGBM | 1.0000 | ? | ? | ? | ? |
| Catalog LOGO (`process_code_FF_vs_other`, `n=120`) | LightGBM | **0.9587** | **0.9937** | ? | **0.0414** (0.0411) | `0.9000 ? 0.1732` (3/12 mixed) |
| Catalog LOGO (`process_code_FF_vs_other`, `n=120`) | Logistic Reg. | 0.7587 | 0.9581 | ? | 0.1282 (0.0847) | `0.7000 ? 0.2646` (3/12 mixed) |
| Phase 4 Slope-Free Baseline (`elev_m` only) | LightGBM | 0.6365 | 0.4109 | 0.287 / 0.168 | 0.1850 (?) | ? |
| Phase 4 Slope-Free Baseline (`elev_m` only) | Logistic Reg. | 0.3424 | 0.2055 | ? | 0.2031 (0.1774) | ? |
| **Phase 5 Zero-Slope (`hand_m` only)** | **LightGBM** | **0.8705** | **0.7663** | **0.732 / 0.577** | **0.1007 (0.0057)** | `0.8570 ? 0.0479` |
| **Phase 5 Zero-Slope (`hand_m` only)** | Logistic Reg. | 0.8392 | 0.6178 | 0.508 / 0.340 | 0.1331 (0.0802) | `0.8424 ? 0.0638` |
| **Phase 5 Zero-Slope (`hand_m + elev_m`)** | **LightGBM** | **0.8907** | **0.7749** | 0.677 / 0.512 | 0.1030 (0.0370) | `0.8805 ? 0.0336` |
| **Phase 5 Hydro (`hand_m + twi_true + elev_m`)** | **LightGBM** | **0.8948** | **0.7862** | **0.700 / 0.539** | **0.0991 (0.0357)** | `0.8851 ? 0.0329` |
| Phase 5 Hydro (`hand_m + twi_true + elev_m`) | Logistic Reg. | 0.8452 | 0.6482 | 0.525 / 0.356 | 0.1282 (0.0529) | `0.8298 ? 0.0639` |
| **Phase 5 Full Hydro + Slope (`+ slope_deg`)** | **LightGBM** | **0.9368** | **0.8884** | **0.827 / 0.704** | **0.0654 (0.0121)** | `0.9297 ? 0.0340` |
| Phase 5 Full Hydro + Slope (`+ slope_deg`) | Logistic Reg. | 0.9031 | 0.8531 | 0.818 / 0.692 | 0.0789 (0.0478) | `0.8819 ? 0.0691` |

![Figure 2: Final 5-block spatial CV ROC, Precision-Recall, and 5-bin calibration reliability curves.](figures/fig2_models_calibration.png)
*Figure 2. Out-of-fold ROC (A), Precision?Recall (B), and 5-bin calibration reliability curves (C) on the QA-clean July 2023 Kullu SAR benchmark (`100,000` finite pixels, 5 spatial blocks), showing non-circular HAND recovery (`0.871` ROC-AUC, `0.006` ECE) over raw elevation (`0.637`) and the residual slope-mask lift (`0.937`).*

---

## 4. Grounded TreeSHAP & Cross-Fold Rank Stability
Out-of-fold TreeSHAP attributions confirm both physical interpretability and the exact mechanism of slope-mask circularity:
* **Event-Process Control (12 LOGO folds, `mean ? = 0.806`, `min = 0.600`):** Driven by `antecedent_3d_mm` (`2.418 ? 0.994`) and `antecedent_15d_mm` (`0.856 ? 0.678`).
* **Hydro-Conditioned Model (`hand_m + twi_true + elev_m`, `mean ? = 1.000`, `min = 1.000` across 10/10 block pairs):** Invariant ranking led by **`hand_m` (`1.421 ? 0.223`)**, followed by `elev_m` (`0.797 ? 0.093`) and `twi_true` (`0.179 ? 0.009`).
* **Full Hydro + Slope Audit (`mean ? = 1.000`, `min = 1.000`):** Adding `slope_deg` shifts top attribution to **`slope_deg` (`1.651 ? 0.266`)** ahead of `hand_m` (`0.798 ? 0.085`), `elev_m` (`0.591 ? 0.095`), and `twi_true` (`0.242 ? 0.024`), directly exposing the residual upstream GEE slope filter.

![Figure 3: Grounded TreeSHAP global attribution and cross-fold Spearman rank stability.](figures/fig3_grounded_xai_stability.png)
*Figure 3. Out-of-fold mean |SHAP| ? SD and pairwise Spearman rank stability (`mean ?`) across the 12-fold event-process control (A), hydro-conditioned `HAND + TWI + Elev` model (B, `mean ? = 1.000`), and full `Hydro + Slope` circularity audit (C, `mean ? = 1.000`).*

---

## 5. Threats to Validity & Future Work
1. **Single-Event Scope & Upstream Slope Filtering:** Although local radar occlusion and JRC permanent-water QA were enforced (`single_event_sar_qa_audited = true`), the July 2023 GEE SAR mask applied slope thresholding upstream. Thus `independent_inundation_polygon_verified` remains `false`; our non-circular **`hand_m` (`0.871`)** and **`hand_m + elev_m` (`0.891`)** models represent the honest geomorphological benchmark rather than multi-storm operational validation.
2. **Mountain Telemetry & Resolution Limits:** Steep topography degrades 0.05? CHIRPS rainfall localization, and sparse public discharge gauges preclude hydrodynamic stage calibration.
3. **Associative, Non-Causal XAI:** TreeSHAP measures conditional feature-prediction associations within the sampled data and must not be interpreted as causal physical flood-trigger mechanisms.
4. **Future Work:** Multi-storm temporal transfer (e.g., September 2018 Beas flood processed directly from raw Sentinel-1 GRD without slope masks) and cross-basin Himalayan testing to promote `independent_inundation_polygon_verified` to `true`.

---

## 6. Conclusion
HydraXAI establishes a complete, fail-closed hydrological benchmark and explainability audit for Himalayan flash-flood modeling. By pairing leakage controls, local Sentinel-1 layover/shadow and JRC permanent-water QA, WhiteboxTools HAND + true D8 TWI conditioning, linear baselines, and invariant (`? = 1.000`) TreeSHAP audits, we disentangle genuine floodplain geometry (`ROC-AUC = 0.871?0.895`, `ECE = 0.006`) from upstream GEE slope-mask circularity (`+0.042` ROC-AUC), delivering a reproducible, thesis-ready research package.

*Phase 5 audit artifact SHA-256 (`outputs/phase5_hydrology/phase5_hand_cv_xai.json`): `62314c4f3f24f382b1e4f5c23098efea5f8f79753d46294e89923f4b6183a8d6`*
