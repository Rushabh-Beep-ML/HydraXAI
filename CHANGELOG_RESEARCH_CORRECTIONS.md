# Research corrections changelog

## 14 December 2026 — audit-driven correction package

- Removed synthetic fallback generation from empirical feature fusion, training and SHAP workflows.
- Removed target-label synthesis from the corrected feature-fusion stage.
- Replaced array-shape-only assumptions with georeferenced raster checks (CRS, affine transform, dimensions and extent).
- Replaced random TWI accumulation with an explicit requirement for a real hydrologically derived flow-accumulation raster.
- Added projected-CRS/metre checks for DEM terrain derivatives.
- Added explicit, product-specific MODIS QA accepted-value configuration rather than asserting a universal QA bit layout.
- Clarified that precipitation resampling aligns grids but does not improve native observational resolution.
- Added group-aware spatial cross-validation and removed claims that spatial dependence is mathematically eliminated.
- Added a fail-closed LightGBM training pipeline requiring independent binary flood-reference labels.
- Reworked SHAP to explain only a saved model fitted to the empirical feature schema.
- Withdrew unsupported AUC/F1 values and corrected public-facing research status.
- Preserved historical research journal entries with a dated integrity addendum.

## Important remaining dependency

The user has confirmed no independent flood-event/inundation reference dataset is currently available. Therefore, empirical supervised model training, flood-susceptibility performance claims and empirical SHAP findings remain blocked until a defensible reference inventory and real input rasters are obtained.
