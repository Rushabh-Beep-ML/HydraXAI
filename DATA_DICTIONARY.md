# Data Dictionary — HydraXAI (`v1.0.0-thesis-final`)

## 1. Spatial Inundation & Hydrological Feature Stack (`EPSG:32643`, `29.38 m`)

| Column / Raster | Source / Engine | Units | Valid Range / QA | Modeling Status | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `hand_m` | WhiteboxTools (`hand_m_32643.tif`) | meters (`m`) | `0 <= x < 5000`, finite | **Active (Zero-Slope)** | Height Above Nearest Drainage derived via Wang & Liu depression filling + D8 flow accumulation (`1 km²` / `1,159`-cell stream threshold). Median `13.89 m` (flooded) vs. `336.36 m` (buffered negative). |
| `twi_true` | WhiteboxTools (`twi_true_32643.tif`) | dimensionless | `-50 < x < 50`, finite | **Active (Hydro)** | True Topographic Wetness Index from D8 specific contributing area (`ln(a / tan(slope))`). Median `6.84` (flooded) vs. `5.48` (negative). |
| `elev_m` | Copernicus GLO-30 (`dem_32643_conditioned_poc.tif`) | meters ASL (`m`) | `x > 0`, warp zeros -> `NaN` | **Active (Baseline)** | Conditioned DEM elevation on `EPSG:32643`. Fails alone along steep valley gradient (`ROC-AUC = 0.6365`). |
| `slope_deg` | WhiteboxTools (`slope_wbt_deg.tif`) | degrees (`°`) | `0 <= x <= 90`, finite | **Circularity Audit** | Local terrain slope. Re-introducing adds `+0.042` ROC-AUC and hijacks #1 TreeSHAP, exposing upstream GEE slope thresholding. |
| `sar_label` | July 2023 S1 SAR (`sar_labels_32643_qa_clean.tif`) | binary (`0`, `1`) | QA-clean (`26,845` pos / `5,099,878` neg) | **Spatial Target** | Locally QA-audited July 2023 Sentinel-1 DESCENDING flood mask after layover/shadow (`-2.76%`), JRC permanent water (`-0.12%`), and `~300 m` anti-leakage buffering. |
| `block_id` | 6×6 Spatial Grid | integer (`0–35`) | Grouped into 5 `GroupKFold` blocks | **CV Grouping Key** | Spatial cross-validation block identifier preventing pixel-level spatial autocorrelation leakage. |

## 2. Event-Catalog Control Variables (`CHIRPS v3.0` + `HiFlo-DAT`, `n = 120`)

> **Resolution & Granularity Notice:** CHIRPS v3.0 has `0.05°` (~5.5 km) native spatial resolution and is **never** presented as 30 m pixel-level rainfall. HiFlo-DAT historical point records are **never** mixed as pixel-level flood/no-flood labels.

| Column | Source | Units | Status | Description |
| :--- | :--- | :--- | :--- | :--- |
| `antecedent_3d_mm` | CHIRPS v3.0 (~5.5 km) | `mm` | **Active (Control)** | Cumulative 3-day antecedent precipitation prior to event window. Top TreeSHAP driver (`2.418 ± 0.994`) in LOGO control. |
| `antecedent_15d_mm` | CHIRPS v3.0 (~5.5 km) | `mm` | **Active (Control)** | Cumulative 15-day antecedent precipitation (~5.5 km). Secondary TreeSHAP driver (`0.856 ± 0.678`). |
| `process_code_FF_vs_other` | HiFlo-DAT | binary (`1` = FF, `0` = other) | **Control Target** | Event-process classification target (`105` flash-flood / `15` non-flash-flood across 12 yearly LOGO folds; 3/12 mixed). |
| `percentile`, `anomaly_*`, `observed_*` | CHIRPS v3.0 | various | **EXCLUDED (Leakage)** | Target-derived rainfall threshold columns; strictly dropped from all active models and retained only in the tautological negative control (`percentile >= 90 -> ROC-AUC = 1.000`). |
| `event_id` | HiFlo-DAT | string / int | **EXCLUDED (ID)** | Row identifier excluded from feature matrices. |
