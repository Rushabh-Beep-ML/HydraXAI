# HydraXAI software verification and evidence boundary

## Test scope
The included tests use small synthetic fixtures only to test software mechanics: terrain derivatives, TWI shape validation, spatial block assignment, grouped-fold separation, and raster fusion. They do not validate flood prediction, hydrological realism, product quality, or Himalayan transferability.

Run from repository root: `python -m pip install -r requirements.txt` then `python -m pytest -q`.

## Empirical data required
Provide aligned, documented predictor GeoTIFFs (`slope_rad.tif`, `twi.tif`, `snow_cover.tif`, `precipitation.tif`) and an independent flood-reference raster. Labels must encode observed flood/event cells as 1, valid non-event reference cells as 0, and unknown cells as NoData. Unknown cells must never be converted to zero.

Coordinates used for 5,000-unit spatial blocks must be in a suitable projected CRS with metre units. Record CRS, resolution, source/version, acquisition dates, QA processing, event/conditioning period, temporal matching, and label-generation protocol.

## Validation boundary
Grouped spatial CV prevents a grid block from appearing in both partitions. Optional buffer excludes neighbouring blocks using a conservative square/Chebyshev rule, not an exact Euclidean buffer. Neither method proves all spatial dependence has been removed. Report block size, buffer distance, class counts, and fold metrics.

## Current evidence status
No empirical flood-reference dataset is included in the supplied project snapshot. Therefore empirical metrics, validated flood susceptibility maps, and empirical SHAP findings cannot currently be reported.
