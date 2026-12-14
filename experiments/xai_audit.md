# HydraXAI explainability audit

## Current status

No empirical SHAP result is accepted from the archived project. The prior explainer could generate synthetic fallback inputs and did not consistently consume the fused dataset schema.

## Revised protocol

1. Load the saved LightGBM model produced by the empirical training workflow.
2. Load the same named predictor columns used during training.
3. Sample rows reproducibly from the empirical evaluation/training table and record the sampling rule.
4. Calculate TreeSHAP values using the fitted model.
5. Save a SHAP summary plot and mean absolute attribution table.
6. Report SHAP as model attribution, not causal effect or proof of physical validity.
7. Assess attribution stability across spatial folds before making claims about consistent feature ranking.

The script intentionally refuses to create synthetic inputs or a substitute model when empirical artifacts are absent.
