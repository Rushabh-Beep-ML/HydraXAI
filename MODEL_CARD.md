# Model Card: HydraXAI (`v1.0.0-thesis-final`)

## Model Details
- **Model Families:** LightGBM (`n_estimators=150`, `learning_rate=0.05`, `num_leaves=31`, `random_state=42`) paired with standardized Logistic Regression (`max_iter=1000`, `random_state=42`).
- **Task:** Binary spatial inundation classification (5-block spatial `GroupKFold`, `100,000` finite pixels) and secondary event-process classification (12-fold yearly LOGO, `n = 120`).
- **Explainability:** Out-of-fold TreeSHAP evaluated strictly on held-out validation folds with pairwise Spearman rank stability.

## Intended Use & Out-of-Scope Uses
- **Intended Use:** Methodological benchmarking, leakage auditing, hydrological feature validation (HAND & true D8 TWI), and XAI stability research in steep Himalayan corridors.
- **Out-of-Scope / Prohibited Use:** Real-time operational flood early warning, emergency evacuation routing, or multi-storm deployment without independent multi-event validation (`independent_inundation_polygon_verified = false`).

## Quantitative Performance Summary (5-Block Spatial CV, 100k Pixels)
- **Zero-Slope `hand_m` (LightGBM):** `ROC-AUC = 0.8705`, `PR-AUC = 0.7663`, `F1 = 0.7316`, `IoU = 0.5768`, `Brier = 0.1007`, `5-Bin ECE = 0.0057`.
- **Zero-Slope `hand_m` (Logistic Regression):** `ROC-AUC = 0.8392`, `PR-AUC = 0.6178`, `Brier = 0.1331`, `ECE = 0.0802`.
- **Hydro-Conditioned `hand_m + twi_true + elev_m` (LightGBM):** `ROC-AUC = 0.8948`, `PR-AUC = 0.7862`, `Brier = 0.0991`, TreeSHAP `mean Spearman ρ = 1.000` (led by `hand_m`).
- **Full Hydro + Slope (LightGBM):** `ROC-AUC = 0.9368`, `PR-AUC = 0.8884`, `IoU = 0.7043`, `Brier = 0.0654` (`+0.042` residual upstream GEE slope-mask lift).

## Ethical, Physical & Interpretability Caveats
- **Non-Causal XAI:** TreeSHAP reflects associative conditional feature attributions within the sampled distribution and must not be interpreted as causal physical flood triggers.
- **Upstream Label Bias:** The July 2023 GEE SAR mask applied slope thresholding upstream; slope-included metrics are diagnostic of circularity rather than proof of operational generalization.
