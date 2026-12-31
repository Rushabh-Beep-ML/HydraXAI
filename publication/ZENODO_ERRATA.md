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
