# HydraXAI

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25765557.svg)](https://doi.org/10.5281/zenodo.25765557)

## Explainable Geospatial Machine Learning for Flood-Susceptibility Research in Kullu and Manali, Himachal Pradesh

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.22982296.svg)](https://doi.org/10.5281/zenodo.22982296)

HydraXAI is an ongoing research-software prototype for preparing geospatial predictors, evaluating spatially grouped machine-learning models, and explaining model outputs. Its intended study area is the Kullu and Manali subdistricts of Himachal Pradesh.

The current repository snapshot does **not** contain independently sourced flood-event or flood-inundation labels. Consequently, it does not yet establish empirical flood-prediction or flood-susceptibility performance.

## Research artifact

**Zenodo DOI:** [10.5281/zenodo.22982296](https://doi.org/10.5281/zenodo.22982296)

## Research status and evidence boundary

The earlier prototype generated a binary `Hazard_Label` from a weighted equation using slope, TWI, snow cover and precipitation. The same variables were then supplied to a classifier. This is a synthetic heuristic target, not independent flood ground truth.

Previously circulated AUC/F1 claims are therefore not reported here as empirical findings. The old CSV and plots should be retained only as clearly labelled prototype artifacts, not used for scientific validation.

The current implementation provides data-ingestion, raster-alignment, feature-fusion, spatial-validation, model-training and explainability workflows. These workflows require real geospatial inputs and independently sourced flood-reference labels before empirical results can be reported.

## Intended study scope

The current working direction is the Kullu and Manali subdistricts of Himachal Pradesh (an administrative area, not a catchment).

The former rectangular coordinate bounds are not a verified catchment boundary and must not be described as coverage of the entire Indian Himalayan Region. Define the final catchment polygons, analysis period and appropriate projected CRS before processing data.

## Current limitation

No independent flood-reference dataset was supplied with the audited project archive. The empirical fusion and training stages must therefore stop until a suitable inventory is acquired and documented. This is an intentional fail-closed design, not a software failure.

## Research methodology and implementation

- **Data ingestion:** Processing workflows for real DEM, MODIS snow-cover and precipitation datasets.
- **Terrain derivatives:** Derivation of terrain predictors from a real projected DEM, with optional aligned flow-accumulation input.
- **Feature fusion:** Alignment and combination of georeferenced predictor rasters with an independently prepared flood-reference raster.
- **Spatial validation:** Spatially grouped cross-validation intended to reduce spatial leakage. Block size and exclusion buffer require study-area-specific justification.
- **Explainability:** TreeSHAP workflow for explaining a trained LightGBM model. SHAP values describe model attribution, not causal hydrological mechanisms or physical validity.

These are implementation capabilities, not evidence of validated flood prediction.

## Current workflow

```powershell
pip install -r requirements.txt
python -m hydraxai.inventory "$HOME\Downloads" "$HOME\Documents" .\data
# edit configs/research.yaml to point at the files found
python -m hydraxai.pipeline --config configs/research.yaml
```

Stages: terrain QA, CHIRPS extraction, rainfall anomaly against 1991-2020 (the last makes thousands of remote reads).
Missing inputs are reported as skipped. Tested on synthetic data only.

## Installation

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Pipeline commands

### 1. Terrain derivatives from a real projected DEM

```powershell
python experiments/src/ingest_srtm.py --dem data/raw/dem_projected.tif --out-dir data/processed/terrain --flow-accumulation data/raw/flow_accumulation_aligned.tif
```

### 2. MODIS snow cover

Provide QA integer values accepted under the exact product documentation:

```powershell
python experiments/src/ingest_modis.py --snow data/raw/modis_snow.tif --qa data/raw/modis_qa.tif --reference data/processed/terrain/slope_rad.tif --accepted-qa 0 --output data/processed/cryosphere/snow_cover.tif
```

### 3. Precipitation alignment

```powershell
python experiments/src/ingest_weather.py --precip data/raw/precipitation.tif --reference data/processed/terrain/slope_rad.tif --output data/processed/atmosphere/precipitation.tif
```

### 4. Feature fusion

Feature fusion requires all four predictor rasters and an independently prepared flood-reference raster:

```powershell
python experiments/src/feature_fusion.py --raster-dir data/processed/model_grid --labels data/processed/flood_reference.tif --output data/processed/fused/training_table.csv
```

### 5. Spatial evaluation and SHAP

```powershell
python experiments/src/train_model.py --data data/processed/fused/training_table.csv --folds 5 --block-size 5000
python experiments/src/shap_explainer.py --data data/processed/fused/training_table.csv --model experiments/outputs/hydraxai_lightgbm.txt
```

`--block-size` is expressed in projected CRS map units (expected metres). Select it using the study-area scale and spatial-autocorrelation analysis; 5,000 m is only a starting configuration, not a validated optimum.

## Important methodological notes

- Do not label all unobserved pixels as non-flooded. Unknown cells must remain NoData or be handled through a documented sampling design.
- Ensure predictor dates precede or otherwise match the flood event according to the stated prediction task; avoid post-event predictors that encode the outcome.
- Separate event dates and catchments appropriately to avoid temporal and spatial leakage.
- Compare against simple baselines and report fold-level metrics, class prevalence, uncertainty and limitations.
- SHAP describes model attribution, not causal hydrological mechanisms.
- Keep the heuristic risk score, if retained, in a separate exploratory analysis and never use it as independent validation labels.
- Distinguish flood susceptibility, forecasting and risk assessment. They require different target definitions, temporal designs and, for risk, exposure and vulnerability information.

## Repository hygiene and reproducibility

Do not commit raw data unless redistribution rights permit it. Record source URLs, product identifiers, dates, CRS, processing parameters, licenses and checksums in a data manifest. Keep generated models and large rasters out of Git unless intentionally versioned with an appropriate data-asset system.

## Testing

Run the automated tests with:

```powershell
python -m pytest -q
```

Synthetic fixtures in the test suite are used to test software mechanics only. They are not empirical flood observations and must not be presented as scientific validation data.

## Current research completion status

- [x] Research software ingestion workflows implemented
- [x] Raster feature-fusion workflow implemented
- [x] Spatial validation workflow implemented
- [x] LightGBM training workflow implemented
- [x] TreeSHAP explanation workflow implemented
- [x] Synthetic-fixture software tests
- [ ] Final catchment boundaries and projected CRS documented
- [ ] Real predictor datasets acquired and documented
- [ ] Independent flood-reference inventory acquired
- [ ] Empirical spatial evaluation completed
- [ ] Model interpretation and limitations assessed
- [ ] Final empirical research paper completed

**Research integrity statement:** HydraXAI is currently a research-software prototype with an intended geospatial study design. No empirical predictive performance or validated hydrological conclusions are claimed in this repository snapshot.
