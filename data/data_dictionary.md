# HydraXAI data dictionary and provenance requirements

## Study scope

Working scope: selected catchments in Uttarakhand and Himachal Pradesh, within the Western Himalaya. Final catchment polygons, time window and projected CRS remain to be specified. The former 75.50–81.50°E, 28.50–33.50°N rectangle is not a catchment inventory and does not represent the entire Indian Himalayan Region.

## Predictor table schema

| Field | Meaning | Unit / requirement |
|---|---|---|
| `longitude_or_x` | Pixel-centre x coordinate | Projected CRS map units; preferably metres |
| `latitude_or_y` | Pixel-centre y coordinate | Projected CRS map units; preferably metres |
| `slope_rad` | Terrain slope derived from DEM | Radians |
| `twi` | Topographic wetness index | Requires hydrologically derived flow accumulation and slope |
| `snow_cover` | Product-specific MODIS snow-cover value | Preserve original scale/units and QA policy in metadata |
| `precipitation` | Precipitation predictor | Preserve source units and accumulation period |
| `flood_event` | Independent flood reference label | 1=observed event/affected; 0=valid reference non-event; unknown=NoData |

## Required provenance for every source layer

Record provider, product name/version, source URL, retrieval date, acquisition/observation date or period, spatial and temporal resolution, native CRS, processing CRS, NoData handling, QA rules, resampling method, license and SHA-256 checksum.

## Critical restrictions

- The former `Hazard_Label` and `Target_Flood_Risk` columns were generated from a weighted predictor equation. They are heuristic synthetic targets, not independent flood observations.
- The archived `hydraxai_training_set.csv` is a synthetic demonstration output and must not be used for empirical model-performance claims.
- Do not convert missing/unknown pixels into non-flood labels.
- Grid equality requires matching CRS, affine transform, dimensions and extent—not merely equal array shapes.
