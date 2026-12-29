> **Scope update (29 December 2026):** the current study area is the Kullu and Manali subdistricts of Himachal Pradesh. Wider-region, data-source and status statements below are historical where they differ. Current plan: `research/label_feasibility.md`.

# HydraXAI research redesign and current evidence status

## Proposed working title

**Explainable Geospatial Machine Learning for Flood-Susceptibility Research in Selected Western Himalayan Catchments**

## Research status

This is a proposed empirical study design, not a completed validation result. The audited archive contains prototype scripts and a synthetic fused table. The user has confirmed that no independent flood-event/inundation reference dataset is currently available.

## Revised research questions

1. Can terrain, cryospheric and meteorological raster layers be harmonised reproducibly over selected Western Himalayan catchments while preserving their native provenance, spatial support and temporal meaning?
2. Once independent flood-event reference data are acquired, how does spatially grouped evaluation compare with random validation for estimating model transfer to geographically distinct areas?
3. Once a model is trained on independent reference labels, what associations between its predictions and input features are identified by SHAP, and how stable are these attributions across spatial folds?

## Hypotheses (testable only after independent labels are acquired)

- H1: Random-split performance estimates may differ from spatially grouped estimates when spatial autocorrelation is present. The direction and magnitude must be measured; no result is assumed in advance.
- H2: Terrain and hydrometeorological variables may contribute differently across catchments and seasons. No fixed feature ranking is assumed in advance.
- H3: SHAP can describe the fitted model's feature attributions. It does not establish causality or stakeholder decision-support effectiveness; the latter requires a separate user study.

## Operational definitions

The present data plan supports a spatial susceptibility study only if labels represent mapped historical flood occurrence/affected locations and predictors are appropriately matched to the event or conditioning period. A forecasting study would additionally require an explicit forecast horizon, event timestamps and predictors available before that horizon. “Flood risk” requires exposure and vulnerability information and should not be used as a synonym for susceptibility.

## Data requirements

- A defined set of catchment boundaries and analysis period.
- A documented DEM and hydrologically derived flow accumulation for TWI.
- Actual MODIS product/version and product-specific QA interpretation.
- Actual precipitation product with units, accumulation interval and dates.
- Independent flood-event/inundation inventory with source, date, positional uncertainty and mapping method.
- A valid non-event/reference sampling design; absence of a mapped event is not automatically proof of no flood.

## Evaluation plan after labels are available

Use spatial groups derived from projected coordinates, with group-aware folds. Report fold-level ROC-AUC, average precision, precision, recall, F1 and class prevalence. Include uncertainty and a spatial buffer sensitivity analysis where feasible. Compare against a simple baseline. Keep hyperparameter tuning inside training folds to avoid optimistic estimates. Report limitations due to event inventory completeness, temporal mismatch, spatial resolution and class sampling.

## Current conclusion

No empirical model metrics, flood susceptibility map or physical validation claim can be reported from the current archive. The current deliverable is a corrected, fail-closed processing and evaluation scaffold. Empirical completion is contingent on obtaining independent reference data and actual source rasters.
