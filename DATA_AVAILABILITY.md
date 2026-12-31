# Data & Code Availability Statement — HydraXAI (`v1.0.0-thesis-final`)

## 1. Code, Verification Tests & Audit Artifacts
- **Repository:** https://github.com/Rushabh-Beep-ML/HydraXAI (MIT License)
- **Immutable Release Tag:** `v1.0.0-thesis-final` (commit `918702b` on `main`)
- **Zenodo Archive:** Concept DOI linking historical baseline `v0.3.0-phase3-qa` (`10.5281/zenodo.25765557`) and final thesis release `v1.0.0-thesis-final`.
- **Included Artifacts:** All benchmark/figure generation scripts (`scripts/run_phase5_hand_benchmark.py`, `scripts/generate_final_figures.py`), `pytest` verification suite (`9 passed`), pinned dependencies (`requirements_v1_0_freeze.txt`), 300-DPI figures + SHA-256 manifest (`publication/figures/figures_manifest.json`), and fail-closed registry (`data/reference/flood_reference_registry.json`).

## 2. Third-Party Geospatial & Meteorological Datasets
| Dataset | Access Portal / Provider | Spatial Resolution | License / Terms |
| :--- | :--- | :--- | :--- |
| **Copernicus GLO-30 DEM** | ESA Copernicus Data Space / OpenTopography | 30 m (reprojected to `29.38 m` EPSG:32643) | Copernicus Open Access License |
| **JRC Global Surface Water v1.5** | EC JRC (`occurrence_70E_40N_v1_5_2024.tif`) | 30 m | Open / EC JRC Reuse Policy |
| **CHIRPS v3.0 Daily Rainfall** | UC Santa Barbara Climate Hazards Center | `0.05°` (~5.5 km) — *not 30 m* | Public Domain / CC-BY |
| **HiFlo-DAT Event Catalog** | Himalayan Flood Database | Point / Event-level (`n = 120`) | Open Academic Research |
| **MODIS MCDWD_L3** | NASA LANCE / Earthdata | 250 m (audit-gate only) | NASA Open Data |
| **July 2023 Sentinel-1 SAR Mask** | External GEE Sentinel-1 IW GRDH DESCENDING | 10 m aligned to `29.38 m` | ESA Copernicus Sentinel Data Terms |

## 3. Documented Agency Portal Gaps
Copernicus EMS Rapid Mapping and ISRO Bhuvan Disaster Services were audited during Phase 3–4 and yielded no exportable multi-event inundation polygons for the Kullu–Manali corridor. Consequently, `independent_inundation_polygon_verified` remains `false` in `data/reference/flood_reference_registry.json`, and multi-storm raw Sentinel-1 GRD processing is scoped to future work.
