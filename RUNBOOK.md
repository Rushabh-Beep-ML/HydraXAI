# HydraXAI runbook (PowerShell)

Run from repository root with `.venv` activated.

## 1. Verify code
`Get-ChildItem experiments\src -Filter *.py | ForEach-Object { python -m py_compile $_.FullName }`
`python -m pytest -q`

## 2. Required real inputs (not included)
- Projected metre-based DEM GeoTIFF.
- Hydrologically derived upstream-cell-count flow-accumulation raster aligned to DEM.
- Snow-cover GeoTIFF and product/version-specific QA raster.
- Precipitation raster with documented temporal accumulation.
- Independent flood event/inundation reference raster: 1=observed event, 0=valid non-event, NoData=unknown.

## 3. Derive terrain
`python experiments\src\ingest_srtm.py --dem data\raw\dem\dem_projected.tif --flow-accumulation data\raw\hydrology\flow_accumulation.tif`

## 4. Align snow and precipitation
Use QA values justified by the exact MODIS product/version documentation; the value below is an example placeholder, not a recommendation.
`python experiments\src\ingest_modis.py --snow data\raw\snow\snow_cover.tif --qa data\raw\snow\snow_qa.tif --reference data\raw\dem\dem_projected.tif --output data\processed\cryosphere\snow_cover.tif --accepted-qa 0`
`python experiments\src\ingest_weather.py --precip data\raw\precipitation\precipitation.tif --reference data\raw\dem\dem_projected.tif --output data\processed\atmosphere\precipitation.tif`

## 5. Fuse aligned predictors and independent labels
Place the four aligned predictor rasters in one directory using the filenames expected by feature_fusion.py, then run:
`python experiments\src\feature_fusion.py --raster-dir data\processed\model_inputs --labels data\raw\flood_reference\flood_reference.tif --output data\processed\fused\training_table.csv`

## 6. Train only after provenance and CRS checks
`python experiments\src\train_model.py --data data\processed\fused\training_table.csv --folds 5 --block-size 5000 --buffer-distance 0`

## 7. Explain the fitted model
`python experiments\src\shap_explainer.py --data data\processed\fused\training_table.csv --model experiments\outputs\hydraxai_lightgbm.txt`

SHAP reports model attributions; it does not prove causality or hydrological validity.
