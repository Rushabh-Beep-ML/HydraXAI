# Dataset Datasheet: HydraXAI Kullu–Manali Benchmark (`v1.0.0-thesis-final`)

*Structured following Gebru et al. (2021), "Datasheets for Datasets."*

## 1. Motivation & Composition
- **Domain:** Kullu–Manali (Beas River) Himalayan corridor (`EPSG:32643`, `76.9°E–77.6°E`, `31.6°N–32.6°N`).
- **Spatial Terrain Stack (`29.38 m` grid):** Conditioned Copernicus GLO-30 DEM (`dem_32643_conditioned_poc.tif`), WhiteboxTools `hand_m_32643.tif`, `twi_true_32643.tif`, and `slope_wbt_deg.tif`.
- **Spatial Inundation Labels:** External July 2023 Sentinel-1 IW GRDH DESCENDING mask (`Flood_Mask_kullu_2023_10m-2.tif`) locally QA-cleaned to `26,845` positives (`26,667` finite post-HAND) and `5,099,878` ~300 m-buffered negatives (`5,081,005` finite post-HAND).
- **Event-Process Catalog Control:** `n = 120` CHIRPS v3.0 event-window precipitation rows (`105` flash-flood, `15` non-flash-flood) spanning 12 yearly folds.

## 2. Collection, QA & Preprocessing
- **Warp Artifact Removal:** Bilinear DEM zero-fill artifacts (`<= 0 m`) masked to `NaN`.
- **Radar Occlusion QA:** Local Sentinel-1 DESCENDING layover + active/passive shadow masking (`37.8°` incidence, `282.0°` look azimuth) removed `764` (`2.76%`) positive pixels.
- **Permanent-Water QA:** JRC Global Surface Water v1.5 (`occurrence_70E_40N_v1_5_2024.tif`, `>= 80%`) removed `33` (`0.12%`) permanent-water positives.
- **Anti-Leakage Buffering:** A ~300 m exclusion buffer around SAR positives prevents same-storm spatial spillover into negative samples.

## 3. Known Limitations & Maintenance
- **Single-Event Scope:** Copernicus EMS and ISRO Bhuvan lacked exportable multi-event Kullu–Manali polygons; multi-storm labels are deferred to future versions.
- **Legacy Sequestration:** Earlier synthetic prototype files are archived under `archive/prototype/` and superseded in `publication/ZENODO_ERRATA.md`.
