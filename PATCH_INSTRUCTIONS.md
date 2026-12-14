# Apply this correction package to your HydraXAI repository

This is an **overlay patch**, not a replacement Git repository. It does not contain or modify your `.git` directory. Apply it on your existing `research-corrections` branch.

## 1. Back up your working tree

From the HydraXAI repository root in PowerShell:

```powershell
git status --short --branch
Copy-Item README.md README.before-research-corrections.md
```

Do not reset, clean, or switch branches. Keep the original synthetic dataset and existing figures for provenance; do not use them as empirical results.

## 2. Copy the files

Extract this ZIP. Copy its folders/files into your HydraXAI repository root and choose **Replace files** when prompted. The overlay includes only the paths listed below:

- `README.md`
- `requirements.txt`
- `data/data_dictionary.md`
- `experiments/model_comparison.md`
- `experiments/xai_audit.md`
- `experiments/src/ingest_srtm.py`
- `experiments/src/ingest_modis.py`
- `experiments/src/ingest_weather.py`
- `experiments/src/feature_fusion.py`
- `experiments/src/spatial_validation.py`
- `experiments/src/train_model.py`
- `experiments/src/evaluate_model.py`
- `experiments/src/shap_explainer.py`
- `research/research_redesign.md` (new)
- `publication/research_summary.md`
- `data/processed/fused/README_SYNTHETIC_DATA_WARNING.md` (new)

The historical research journal, proposal, hypotheses and governance documents are not overwritten by this patch. Review the new `research/research_redesign.md` as the current methodological addendum; reconcile the older documents after the empirical data plan is settled.

## 3. Install dependencies

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 4. Verify syntax and core functions

```powershell
python -m compileall experiments/src
```

Expected: no syntax errors.

## 5. Important: do not run model training yet

You confirmed that you currently have no independent flood-event/flood-inundation reference data. The new `feature_fusion.py` and `train_model.py` intentionally refuse to synthesize labels or substitute random data. Training can only proceed after actual aligned predictor rasters and an independent reference-label raster are supplied.

## 6. Verify Git changes

```powershell
git status --short --branch
git diff --check
git diff --stat
```

Review every changed file before committing. Do not push or create a new public release until the research claims and dataset provenance are reviewed.
