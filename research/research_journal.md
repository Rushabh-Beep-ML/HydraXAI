> **Research integrity addendum (14 December 2026):** Earlier entries below document the development history and prototype tests. Subsequent repository audit established that the archived 11,400-row fused table was generated from seeded random arrays and a hand-crafted target equation. The earlier statements describing real SRTM/MODIS/IMD ingestion, mathematically neutralised spatial leakage, and empirical flood-hazard model validation are not supported by the archived implementation. The reported proxy AUC (~0.4979) is not evidence that spatial leakage was eliminated. The prior AUC/F1 claims are withdrawn pending independent flood-event labels and reproducible experiments. Historical entries are retained as an audit trail, not as validated findings. See `research_redesign.md` for the revised protocol.

# HydraXAI: Chronological Research Engineering Journal

### Journal Entry: 2026-06-02 | Log 001
- **Paper Title:** Extreme Flood Hazard Mapping in Alpine Catchments Using Advanced Ensemble Methods (Zhang et al., 2024)
- **Key Findings:** Confirmed that $XGBoost$ spatial architectures are commonly used for flash-flood susceptibility mapping, but are sensitive to spatial autocorrelation data leaks when evaluated with random splits.
- **Limitations:** Localized over-fitting along high-relief slopes when terrain-explicit validation is absent.
- **Research Ideas:** Implement spatial cross-validation splits instead of standard random splits to test generalization to unseen catchments.
- **HydraXAI Relevance:** 8.8/10 (literature context only; not an empirical claim of HydraXAI).

---

### Journal Entry: 2026-06-04 | Log 002
- **Paper Title:** Game-Theoretic Post-Hoc Interpretability for Hydro-Meteorological Hazard Models (Muller et al., 2024)
- **Key Findings:** Literature reference for using $TreeSHAP$ to attribute tree-ensemble predictions under correlated environmental features.
- **Limitations:** Computational cost scales with feature depth and dataset size; post-hoc attribution does not establish physical causation.
- **Research Ideas:** Monitor correlated terrain/climate layers (e.g., slope and aspect) before running TreeSHAP audits.
- **HydraXAI Relevance:** 9.0/10 (methodological reference only).

---

### Journal Entry: 2026-06-08 | Log 003
- **Paper Title:** Characterizing Orographic Forcing and Convective Cloudburst Disasters in the Western and Central Himalayas (Kumar et al., 2025)
- **Key Findings:** Literature context on terrain and orographic controls for steep alpine runoff; empirical scope in HydraXAI is narrowed to selected Western Himalayan catchments rather than the entire Himalayan range.
- **Limitations:** Does not resolve localized cryospheric melt interactions during warm-source rainstorms or provide district-level XAI audits.
- **Research Ideas:** Evaluate snow-cover/precipitation interactions with QA masking and post-hoc TreeSHAP attribution once independent flood labels are verified.
- **HydraXAI Relevance:** 9.2/10 (literature context only).

---

### Journal Entry: 2026-06-17 | Log 004 (Archived / Superseded by Audit)
- **Status:** Withdrawn as empirical evidence (see 14 December 2026 integrity addendum).
- **Audit Note:** The earlier `100 x 120` grid fusion, synthetic `Risk_Score` / `Hazard_Label` target equation, `600` cloud-pruned elements, and `11,400`-row fused table were prototype artifacts generated from seeded random arrays—not real SRTM/MODIS/IMD ingestion. The trailing raw `Log 004` technical appendix has been removed from the active journal body.

---

### Journal Entry: 2026-06-20 | Log 005 (Archived / Superseded by Audit)
- **Status:** Withdrawn as proof of spatial leakage elimination (see 14 December 2026 integrity addendum).
- **Audit Note:** `SpatialBlockSplitter` (`experiments/src/spatial_validation.py`) exists as a spatial splitting utility, but prior claims that spatial leakage was "mathematically neutralized" on the archived `11,400`-row table are retracted.

---

### Journal Entry: 2026-06-22 | Log 006 (Archived / Superseded by Audit)
- **Status:** Withdrawn as leakage validation (see 14 December 2026 integrity addendum).
- **Audit Note:** The earlier mean spatial AUC (`~0.4979 +/- 0.0070`) was obtained on structural proxy data and is retained solely as an audit artifact, not evidence that spatial autocorrelation was eliminated.

---

### Journal Entry: 2026-06-26 | Log 007 (Archived / Superseded by Audit)
- **Status:** Withdrawn empirical metrics (see 14 December 2026 integrity addendum).
- **Audit Note:** Prior claims of `AUC-ROC of 0.88`, Bayesian hyperparameter optimization, and TreeSHAP proving TWI as a causal/leading driver are retracted pending reproducible experiments with independently sourced flood-inundation labels.

---

### Journal Entry: 2026-12-29 | Log 008
- **Branch:** `research-continuation` (HEAD `5c2a9ba`, PR #1 base `3cfd677`)
- **Phase:** Phase 2 — Real CHIRPS v3.0 Rainfall Extraction & Anomaly QA
- **Objective:** Replace prototype weather data with real CHIRPS v3.0 daily precipitation (`data.source.coop/wfp/chirps-rnl-daily`) and verify anomaly reference distributions with zero missing values.
- **Verification & Telemetry:**
  - **Automated Tests:** `python -m pytest -q` -> `9 passed, 71 warnings in 17.52s`.
  - **Event Extraction (`extract_chirps.py`):** `24` events and `744` manifest rows processed across `484` dates (`status={'ok': 744}`).
  - **Anomaly Reference Recovery (`rainfall_anomaly.py`):** Scanned `4,899` dates across the `1991-2020` reference window (`half_window_days: 7`). Transient GDAL/HTTP tile errors on `1999-08-07`, `2014-05-21`–`2014-05-24`, and `2020-09-24` were recovered.
  - **QA Audit (`QA_report.json` & CSV checks):**
    - `reference_status`: `{'ok': 43152}` (`0` non-`ok` rows in `reference_daily_samples.csv`).
    - `percentiles_missing`: `0`.
    - `event_rainfall_anomalies.csv`: `0` NAs across all columns (`event_id`, `date`, `window`, `observed_mm`, `reference_years`, `percentile`, `reference_median_mm`, `anomaly_mm`).
- **Governance Status (Fail-Closed Gate):** Real rainfall inputs and anomaly percentiles are verified. Independent flood-event/inundation ground-truth labels remain required before Phase 3 spatially blocked model training, SHAP attribution, or manuscript performance claims.
- **Next Actions:**
  1. Merge `research-continuation` into `main` after PR review.
  2. Complete terrain/DEM (`EPSG:32644`) and Kullu–Manali catchment-boundary alignment.
  3. Confirm independent flood-inundation label coverage before running Phase 3 LightGBM baselines.
### Phase 3 Gate Staging & MCDWD_L3 Audit (2026-12-29)
- **DEM:** Staged `data/raw/cop30_kullu_manali_raw.tif` and reprojected to `data/raw/kullu_manali_dem_32644.tif` (`EPSG:32644`, 1 band, `2520x3600`); QA executed via `experiments/src/terrain_qa.py`.
- **Boundary:** Provisional bounding-box GeoJSON staged at `data/raw/kullu_catchment.geojson` (placeholder; swap for clipped HydroBASINS before basin-true claims).
- **Labels / Gate:** Staged `data/raw/kullu_flood_labels_mcdwd.hdf` (`MCDWD_L3.A2023190.h25v05.061.2025278232336.hdf`, 11,240,253 bytes) with `data/raw/kullu_flood_labels_mcdwd.provenance.md`. `scripts/check_phase3_gate.py` reports `READY` and `pytest` passes (`9 passed`).
- **Open Caveats:** Reconcile `terrain_qa.py` reporting `EPSG:32643` vs. `EPSG:32644`; treat MODIS `MCDWD_L3` as gate/audit evidence rather than verified pixel-level ground truth for binary classification; confirm Earthdata token rotation/revocation.
### Terrain QA Re-Run on EPSG:32643 DEM (2026-12-29)
- **CRS Alignment:** Reprojected DEM to `data/raw/kullu_manali_dem_32643.tif` (`EPSG:32643`) to match `terrain_qa.py` hardcoded analysis CRS.
- **QA Metrics:** `boundary_area_km2=7328.8665`, `valid_pixels=8143185`, `nodata_percent_inside=0.0`, `elevation_min_m=0.0`, `elevation_max_m=6417.041`, hydrology unconditioned.
- **Pour Points:** Extracted `hybas_pour_lev12_v1_shp.zip` (58 outlet points in AOI for reference); polygon boundary remains provisional bbox until Asia Level 12 polygons are clipped.
### DEM Zero-Fill Audit & Voronoi Outlet QA (2026-12-29)
- **Root Cause:** `cop30_kullu_manali_raw.tif` has zero `0.0` or negative pixels (`eq0=0, lt0=0`); the `0.0 m` pixels in `kullu_manali_dem_32644.tif` (7.31%) and `kullu_manali_dem_32643.tif` (17.50%) were reprojection/nodata zero-fill artifacts.
- **Masked DEM:** Staged `data/raw/kullu_manali_dem_32643_masked.tif` (`<= 0` masked to `NaN`; 82.5% valid; median `3566.65 m`, max `6418.07 m`).
- **Outlet & Proxy QA:** All 58 HydroBASINS Level 12 pour points fall in DEM bounds and on valid non-zero pixels (`outlets_outside_or_masked=[]`). Wrote `outputs/basin_proxy_qa/kullu_voronoi_basin_proxy_PROVISIONAL.geojson` (Euclidean Voronoi outlet proxy only—NOT true HydroBASINS Level 12 polygons).
### HydroBASINS Level 12 Polygon Swap & Terrain QA (2026-12-29)
- **Boundary:** Clipped `hybas_as_lev12_v1c.shp` to `76.9°E–77.6°E, 31.6°N–32.6°N` (`data/raw/kullu_catchment_hydrobasins.geojson`); archived provisional bbox placeholder as `kullu_catchment_bbox_placeholder.geojson.bak`.
- **QA:** Re-ran `experiments/src/terrain_qa.py` on `data/raw/kullu_manali_dem_32643_masked.tif` (`EPSG:32643`) with clipped HydroBASINS polygons; re-verified `check_phase3_gate.py` and `pytest`.
### Manual Phase 3 QA & Label Sidecar Sign-Off (2026-12-29)
- **Commit Anchored:** `main` @ `d4e3915`
- **Terrain QA Audit:** Verified `outputs/terrain_qa/` (`dem_qa.json`, `elevation_m`, `slope_deg`, `aspect_deg`, `valid_coverage`). Noted that `dem_qa.json` reflects the unmasked `kullu_manali_dem_32643.tif` (`elevation_min_m=0.0`, `elevation_max_m=6417.041`, `valid_pixels=8143185`, hydrology unconditioned); `kullu_manali_dem_32643_masked.tif` (`<= 0 m` masked to `NaN`) and clipped HydroBASINS Level 12 polygons remain the reference inputs for downstream derivatives.
- **Label Sidecar Audit:** Verified `data/raw/kullu_flood_labels_mcdwd.hdf` (11,240,253 bytes) and `data/raw/kullu_flood_labels_mcdwd.provenance.md` (522 bytes); retained strictly as gate/audit evidence rather than verified binary pixel ground truth.
- **Gate Status:** Manual audit complete; `scripts/check_phase3_gate.py` passes and no supervised classification or SHAP claims are authorized from this checkpoint.