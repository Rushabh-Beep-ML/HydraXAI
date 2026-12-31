# HydraXAI Reproducibility Readiness Sheet (`v1.0.0-thesis-final`)

## 1. Environment & Determinism
- **Git Tag / Commit:** `v1.0.0-thesis-final` on `main` (`918702b`)
- **Python Environment:** Python 3.11, exact pinned dependencies in `requirements_v1_0_freeze.txt`
- **Hydrology Engine:** `WhiteboxTools` (Wang & Liu depression fill + D8 flow accumulation, `29.38 m` pixel spacing, `1 km²` / `1,159`-cell stream threshold)
- **Random Seed:** `42` (NumPy `default_rng(42)`, LightGBM `random_state=42`, LogisticRegression `random_state=42`)
- **Automated Verification:** `python -m pytest -q` -> `9 passed`

## 2. Artifact-to-Script Traceability
| Thesis Table / Figure | Generating Script | Primary Output Artifact |
| :--- | :--- | :--- |
| Figure 1 (Corridor DEM, 6x6 Blocks & S1/JRC QA) | `scripts/generate_phase4_figures.py` | `publication/figures/fig1_corridor_qa_blocks.png` |
| Phase 5 HAND + True D8 TWI & 5-Block Spatial CV | `scripts/run_phase5_hand_benchmark.py` | `outputs/phase5_hydrology/phase5_hand_cv_xai.json` |
| Figure 2 (ROC, PR & 5-Bin Calibration) | `scripts/generate_final_figures.py` | `publication/figures/fig2_models_calibration.png` |
| Figure 3 (Grounded TreeSHAP & Rank Stability) | `scripts/generate_final_figures.py` | `publication/figures/fig3_grounded_xai_stability.png` |
| Figure Cryptographic Manifest | `scripts/generate_final_figures.py` | `publication/figures/figures_manifest.json` |

## 3. One-Command Reproduction Steps
```bash
git clone https://github.com/Rushabh-Beep-ML/HydraXAI.git
cd HydraXAI
git checkout v1.0.0-thesis-final
pip install -r requirements_v1_0_freeze.txt
python scripts/run_phase5_hand_benchmark.py
python scripts/generate_final_figures.py
python -m pytest -q
```

## 4. Verification Gates (`data/reference/flood_reference_registry.json`)
- `single_event_sar_qa_audited`: `true`
- `hydrological_hand_conditioned`: `true`
- `independent_inundation_polygon_verified`: `false` (single July 2023 storm; multi-storm transfer deferred to Future Work)
