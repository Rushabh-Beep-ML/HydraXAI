# Changelog — HydraXAI

All notable research milestones, audits, and immutable releases of HydraXAI are documented here.

## [v1.0.0-thesis-final] — Final PhD Thesis Chapter & Publication Release
- **Hydrological Conditioning (Phase 5):** Computed true Height Above Nearest Drainage (`hand_m_32643.tif`) and specific-contributing-area D8 TWI (`twi_true_32643.tif`) at `29.38 m` via `WhiteboxTools` (Wang & Liu depression fill + D8 flow accumulation, `1 km²` / `1,159`-cell stream threshold), confirming a 24.2× vertical HAND separation (`13.89 m` flooded vs. `336.36 m` hillslopes).
- **Non-Circular Spatial-CV Benchmark:** Zero-slope `hand_m` alone recovered `ROC-AUC = 0.8705`, `PR-AUC = 0.7663`, `F1 = 0.7316`, `IoU = 0.5768`, `Brier = 0.1007`, `5-Bin ECE = 0.0057` (LightGBM), decisively outperforming Logistic Regression (`0.8392`, `0.6178`, `0.1331`, `0.0802`) and raw elevation (`0.6365`).
- **Invariant Grounded XAI:** Out-of-fold TreeSHAP achieved `mean Spearman ρ = 1.000` (`min = 1.000`, 10/10 block pairs), led by `hand_m` (`1.421 ± 0.223`) in `hand_m + twi_true + elev_m` (`ROC-AUC = 0.8948`) and shifting to `slope_deg` (`1.651 ± 0.266`) in `full_hydro_slope` (`0.9368`, isolating `+0.042` upstream GEE slope-mask lift).
- **Production & Governance:** Regenerated 300-DPI figures (`publication/figures/` + SHA-256 manifest), unified `publication/paper_draft.md`, froze `requirements_v1_0_freeze.txt`, verified `9 passed` `pytest` checks, and added `CITATION.cff`, `REPRODUCIBILITY.md`, `MODEL_CARD.md`, `DATASHEET.md`, `DATA_DICTIONARY.md`, `DATA_AVAILABILITY.md`, and `CHANGELOG.md`.

## [v0.5.0-phase4-audit] — Local SAR QA, Linear Baselines & Circularity Diagnosis
- Applied local Sentinel-1 descending layover/shadow masking (`-764` px / `2.76%`) and JRC Global Surface Water v1.5 permanent-water filtering (`-33` px / `0.12%`).
- Diagnosed upstream GEE slope-mask circularity via LightGBM vs. Logistic Regression parity on slope-dominated features and elevation-only collapse (`0.6365` / `0.3424`).
- Established 12-fold catalog LOGO event-process control (`ROC-AUC = 0.9587` LGBM vs. `0.7587` LogReg; TreeSHAP `mean ρ = 0.8061`).

## [v0.4.0-empirical-poc] — Real-Data Transition & Leakage Negative Control
- Transitioned from sequestered synthetic prototypes (`archive/prototype/`) to real Copernicus GLO-30 DEM, CHIRPS v3.0, and July 2023 SAR data.
- Documented tautological rainfall leakage negative control (`percentile >= 90 -> ROC-AUC = 1.000`).

## [v0.3.0-phase3-qa] — Historical Zenodo Baseline (`10.5281/zenodo.25765557`)
- Initial fail-closed QA gate architecture and provenance errata (`publication/ZENODO_ERRATA.md`).

## [v0.1.1] — Initial Repository Scaffolding
- Early exploratory framework and initial `CITATION.cff`.
