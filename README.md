# HydraXAI
## Explainable Geospatial Machine Learning for Flood-Susceptibility Research in Selected Western Himalayan Catchments

HydraXAI is an ongoing research prototype for preparing geospatial predictors, evaluating spatially grouped machine-learning models, and explaining model outputs. The current repository snapshot does **not** contain independently sourced flood-event or flood-inundation labels. Consequently, it does not yet establish empirical flood-prediction or susceptibility performance.

### Research status and evidence boundary

The earlier prototype generated a binary `Hazard_Label` from a weighted equation using slope, TWI, snow cover and precipitation. The same variables were then supplied to a classifier. This is a synthetic heuristic target, not independent flood ground truth. The previously circulated AUC/F1 claims are therefore not reported here as empirical findings. The old CSV and plots should be retained only as clearly labelled prototype artifacts, not used for scientific validation.

### Intended study scope

The current working direction is selected catchments in Uttarakhand and Himachal Pradesh, within the Western Himalaya. The former rectangular coordinate bounds are not a verified catchment boundary and must not be described as coverage of the entire Indian Himalayan Region. Define the final catchment polygons, analysis period and projected CRS before processing data.

### Processing workflow

1. Obtain a real DEM and document provider, product/version, acquisition/source date, license and checksum.
2. Reproject/crop the DEM to a suitable projected CRS with metre units. Derive slope and aspect. TWI is only calculated when a hydrologically derived flow-accumulation raster is supplied and exactly aligned.
3. Supply actual MODIS snow-cover and QA rasters. Interpret QA values according to the exact product/version documentation; the script does not assume universal QA bit meanings.
4. Supply an actual precipitation GeoTIFF. Resampling aligns grids but does not create finer observational resolution.
5. Supply an independent flood-event/inundation reference raster, with 1=event, 0=valid non-event/reference, and NoData=unknown. Document how labels were mapped in space and time.
6. Fuse only rasters with identical CRS, transform, dimensions and extent.
7. Train/evaluate using spatially grouped folds. This reduces direct train/test block overlap but does not prove all spatial dependence is removed; a buffer sensitivity analysis is still recommended.
8. Generate SHAP explanations only from the trained model and empirical feature table.

### Current limitation

No independent flood reference dataset was supplied with the audited project archive. The empirical fusion and training stages must therefore stop until a suitable inventory is acquired and documented. This is an intentional fail-closed design, not a software failure.

### Installation

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Commands

Terrain derivatives from a real projected DEM:

```powershell
python experiments/src/ingest_srtm.py --dem data/raw/dem_projected.tif --out-dir data/processed/terrain --flow-accumulation data/raw/flow_accumulation_aligned.tif
```

MODIS snow cover (provide QA integer values accepted under the exact product documentation):

```powershell
python experiments/src/ingest_modis.py --snow data/raw/modis_snow.tif --qa data/raw/modis_qa.tif --reference data/processed/terrain/slope_rad.tif --accepted-qa 0 --output data/processed/cryosphere/snow_cover.tif
```

Precipitation alignment:

```powershell
python experiments/src/ingest_weather.py --precip data/raw/precipitation.tif --reference data/processed/terrain/slope_rad.tif --output data/processed/atmosphere/precipitation.tif
```

Feature fusion requires all four predictor rasters and an independently prepared flood-reference raster:

```powershell
python experiments/src/feature_fusion.py --raster-dir data/processed/model_grid --labels data/processed/flood_reference.tif --output data/processed/fused/training_table.csv
```

Spatial evaluation and SHAP:

```powershell
python experiments/src/train_model.py --data data/processed/fused/training_table.csv --folds 5 --block-size 5000
python experiments/src/shap_explainer.py --data data/processed/fused/training_table.csv --model experiments/outputs/hydraxai_lightgbm.txt
```

`--block-size` is expressed in the projected CRS map units (expected metres). Select it using the study-area scale and spatial-autocorrelation analysis; 5,000 m is only a starting configuration, not a validated optimum.

### Important methodological notes

- Do not label all unobserved pixels as non-flooded. Unknown cells must remain NoData or be handled through a documented sampling design.
- Ensure predictor dates precede or otherwise match the flood event according to the stated prediction task; avoid post-event predictors that encode the outcome.
- Separate event dates and catchments appropriately to avoid temporal and spatial leakage.
- Compare against simple baselines and report fold-level metrics, class prevalence, uncertainty and limitations.
- SHAP describes model attribution, not causal hydrological mechanisms.
- Keep the heuristic risk score, if retained, in a separate exploratory analysis and never use it as independent validation labels.

### Repository hygiene

Do not commit raw data unless redistribution rights permit it. Record source URLs, product identifiers, dates, CRS, processing parameters, licenses and checksums in a data manifest. Keep generated models and large rasters out of Git unless intentionally versioned with an appropriate data-asset system.
