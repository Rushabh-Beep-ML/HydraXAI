> **Scope update (29 December 2026):** the current study area is the Kullu and Manali subdistricts of Himachal Pradesh. Wider-region, data-source and status statements below are historical where they differ. Current plan: `research/label_feasibility.md`.

# HydraXAI: Research Summary

## Project status

HydraXAI is an explainable geospatial machine-learning research prototype intended for flood-susceptibility research in selected Western Himalayan catchments. The audited project archive does not contain independent flood-event or inundation labels. Its existing fused CSV was reproduced from seeded random arrays and a hand-crafted risk equation. It is therefore a synthetic software-demonstration artifact, not an empirical training dataset.

## Corrected methodology

The revised pipeline accepts georeferenced DEM, MODIS snow-cover/QA, precipitation and independent flood-reference rasters. It checks geospatial grid identity before feature fusion, does not synthesize target labels, performs group-aware spatial cross-validation, and generates SHAP explanations only for a model trained on empirical labels.

## Results

No empirical predictive performance results are currently available. Previously circulated AUC-ROC and F1-score values are withdrawn from the scientific summary because they are not supported by traceable independent flood labels and reproducible experiment outputs.

## Limitations and next requirement

The immediate research dependency is an independently sourced flood-event/inundation inventory, accompanied by valid non-event/reference sampling and temporal matching. Until then, HydraXAI should be described as a prototype processing and evaluation framework, not a validated flood-prediction system.
