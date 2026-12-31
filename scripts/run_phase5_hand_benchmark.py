"""Phase 5: WhiteboxTools HAND + true D8 TWI conditioning, 5-block spatial CV, and TreeSHAP stability."""
import hashlib
import json
import warnings
from itertools import combinations
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd
import rasterio
import shap
from scipy.stats import spearmanr
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    f1_score,
    jaccard_score,
    roc_auc_score,
)
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from whitebox import WhiteboxTools

warnings.filterwarnings("ignore", category=UserWarning)

ROOT = Path(".").resolve()
DEM_IN = ROOT / "outputs/terrain_phase4/dem_32643_conditioned_poc.tif"
LBL_IN = ROOT / "outputs/phase4_reference_labels/sar_labels_32643_qa_clean.tif"
OUT_DIR = ROOT / "outputs/phase5_hydrology"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def ece_score(y_true, y_prob, n_bins=5):
    y_true = np.asarray(y_true, dtype=float)
    y_prob = np.asarray(y_prob, dtype=float)
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (y_prob >= lo) & (y_prob <= hi if hi == 1.0 else y_prob < hi)
        if m.any():
            ece += (m.sum() / len(y_true)) * abs(y_true[m].mean() - y_prob[m].mean())
    return float(ece)


def extract_pos_shap(sv):
    if isinstance(sv, list):
        return np.asarray(sv[1], dtype=float)
    arr = np.asarray(sv, dtype=float)
    return arr[:, :, 1] if arr.ndim == 3 else arr


def mean_pairwise_spearman(mats):
    if len(mats) < 2:
        return {"mean_rho": None, "min_rho": None, "n_pairs": 0}
    rhos = []
    for a, b in combinations(mats, 2):
        r, _ = spearmanr(a, b)
        if np.isfinite(r):
            rhos.append(float(r))
    return {
        "mean_rho": round(float(np.mean(rhos)), 4) if rhos else None,
        "min_rho": round(float(np.min(rhos)), 4) if rhos else None,
        "n_pairs": len(rhos),
    }


# ---------------------------------------------------------------------
# 1. Hydrological Conditioning (WhiteboxTools: Wang & Liu + D8 + HAND + True TWI)
# ---------------------------------------------------------------------
dem_clean = OUT_DIR / "dem_32643_clean_wbt.tif"
with rasterio.open(DEM_IN) as src:
    elev = src.read(1).astype(np.float32)
    prof = src.profile.copy()
    res_x, res_y = float(abs(src.transform.a)), float(abs(src.transform.e))
    nd = src.nodata

valid_dem = np.isfinite(elev) & (elev > 0)
if nd is not None:
    valid_dem &= (elev != nd)

prof.update(dtype="float32", nodata=-9999.0, compress="lzw")
with rasterio.open(dem_clean, "w", **prof) as dst:
    dst.write(np.where(valid_dem, elev, -9999.0).astype(np.float32), 1)

wbt = WhiteboxTools()
wbt.set_working_dir(str(OUT_DIR))
wbt.set_verbose_mode(False)

dem_filled = OUT_DIR / "dem_filled_wbt.tif"
fa_cells = OUT_DIR / "d8_flow_accum_cells.tif"
fa_sca = OUT_DIR / "d8_flow_accum_sca.tif"
streams = OUT_DIR / "streams_1km2.tif"
hand_tif = OUT_DIR / "hand_m_32643.tif"
slope_tif = OUT_DIR / "slope_wbt_deg.tif"
twi_tif = OUT_DIR / "twi_true_32643.tif"

stream_thresh_cells = max(50, int(round(1_000_000.0 / (res_x * res_y))))

wbt.fill_depressions_wang_and_liu(str(dem_clean), str(dem_filled))
wbt.d8_flow_accumulation(str(dem_filled), str(fa_cells), out_type="cells")
wbt.d8_flow_accumulation(str(dem_filled), str(fa_sca), out_type="specific contributing area")
wbt.extract_streams(str(fa_cells), str(streams), threshold=stream_thresh_cells)
wbt.elevation_above_stream(str(dem_filled), str(streams), str(hand_tif))
wbt.slope(str(dem_filled), str(slope_tif), units="degrees")
wbt.wetness_index(str(fa_sca), str(slope_tif), str(twi_tif))

# ---------------------------------------------------------------------
# 2. Load Rasters & Physical Sanity Check
# ---------------------------------------------------------------------
with rasterio.open(hand_tif) as h, rasterio.open(twi_tif) as t, rasterio.open(slope_tif) as s, rasterio.open(LBL_IN) as l:
    hand = h.read(1).astype(np.float32)
    h_nd = h.nodata
    twi = t.read(1).astype(np.float32)
    t_nd = t.nodata
    slope_deg = s.read(1).astype(np.float32)
    s_nd = s.nodata
    lbl = l.read(1)

valid = valid_dem & np.isin(lbl, [0, 1])
valid &= np.isfinite(hand) & (hand >= 0) & (hand < 5000)
valid &= np.isfinite(twi) & (twi > -50) & (twi < 50)
valid &= np.isfinite(slope_deg) & (slope_deg >= 0) & (slope_deg <= 90)
if h_nd is not None:
    valid &= (hand != h_nd)
if t_nd is not None:
    valid &= (twi != t_nd)
if s_nd is not None:
    valid &= (slope_deg != s_nd)

pos_mask = valid & (lbl == 1)
neg_mask = valid & (lbl == 0)

sanity = {
    "engine": "WhiteboxTools (Wang & Liu fill + D8 flow accumulation + HAND + true TWI)",
    "pixel_resolution_m": [round(res_x, 2), round(res_y, 2)],
    "stream_threshold_cells_1km2": int(stream_thresh_cells),
    "valid_flood_positives": int(pos_mask.sum()),
    "valid_buffered_negatives": int(neg_mask.sum()),
    "hand_m_positives": {
        "median": round(float(np.median(hand[pos_mask])), 2),
        "p25": round(float(np.percentile(hand[pos_mask], 25)), 2),
        "p75": round(float(np.percentile(hand[pos_mask], 75)), 2),
    },
    "hand_m_negatives": {
        "median": round(float(np.median(hand[neg_mask])), 2),
        "p25": round(float(np.percentile(hand[neg_mask], 25)), 2),
        "p75": round(float(np.percentile(hand[neg_mask], 75)), 2),
    },
    "twi_true_positives_median": round(float(np.median(twi[pos_mask])), 2),
    "twi_true_negatives_median": round(float(np.median(twi[neg_mask])), 2),
}
(OUT_DIR / "phase5_hydrology_sanity.json").write_text(json.dumps(sanity, indent=2), encoding="utf-8")

# ---------------------------------------------------------------------
# 3. 5-Block Spatial CV (100k Finite Pixels) + Grounded TreeSHAP
# ---------------------------------------------------------------------
H, W = lbl.shape
rr, cc = np.indices((H, W))
block_id = ((rr * 6) // H) * 6 + ((cc * 6) // W)

rng = np.random.default_rng(42)
pos_idx = rng.choice(np.flatnonzero(pos_mask), size=min(25000, int(pos_mask.sum())), replace=False)
neg_idx = rng.choice(np.flatnonzero(neg_mask), size=min(75000, int(neg_mask.sum())), replace=False)
sel = np.concatenate([pos_idx, neg_idx])
rng.shuffle(sel)

y = lbl.ravel()[sel].astype(int)
groups = block_id.ravel()[sel]
X_all = pd.DataFrame({
    "hand_m": hand.ravel()[sel],
    "twi_true": twi.ravel()[sel],
    "elev_m": elev.ravel()[sel],
    "slope_deg": slope_deg.ravel()[sel],
})

feature_sets = {
    "hand_only_no_slope": ["hand_m"],
    "hand_elev_no_slope": ["hand_m", "elev_m"],
    "hand_twi_elev": ["hand_m", "twi_true", "elev_m"],
    "full_hydro_slope": ["hand_m", "twi_true", "elev_m", "slope_deg"],
}

gkf = GroupKFold(n_splits=5)
results = {}

for name, cols in feature_sets.items():
    X = X_all[cols]
    oof_lgb = np.zeros(len(y))
    oof_lr = np.zeros(len(y))
    f_lgb, f_lr, shap_folds = [], [], []

    for tr, va in gkf.split(X, y, groups):
        m_lgb = lgb.LGBMClassifier(n_estimators=150, learning_rate=0.05, num_leaves=31, random_state=42, verbose=-1)
        m_lgb.fit(X.iloc[tr], y[tr])
        p_lgb = m_lgb.predict_proba(X.iloc[va])[:, 1]
        oof_lgb[va] = p_lgb

        m_lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, random_state=42))
        m_lr.fit(X.iloc[tr], y[tr])
        p_lr = m_lr.predict_proba(X.iloc[va])[:, 1]
        oof_lr[va] = p_lr

        for store, p in [(f_lgb, p_lgb), (f_lr, p_lr)]:
            pred = (p >= 0.5).astype(int)
            store.append({
                "roc_auc": float(roc_auc_score(y[va], p)),
                "pr_auc": float(average_precision_score(y[va], p)),
                "f1": float(f1_score(y[va], pred, zero_division=0)),
                "iou": float(jaccard_score(y[va], pred, zero_division=0)),
                "brier": float(brier_score_loss(y[va], p)),
                "ece": ece_score(y[va], p, 5),
            })

        if len(cols) >= 3:
            va_sub = rng.choice(va, size=min(2000, len(va)), replace=False)
            sv = extract_pos_shap(shap.TreeExplainer(m_lgb).shap_values(X.iloc[va_sub]))
            shap_folds.append(np.abs(sv).mean(axis=0))

    def pack(oof, folds):
        pred = (oof >= 0.5).astype(int)
        return {
            "oof_roc_auc": round(float(roc_auc_score(y, oof)), 4),
            "oof_pr_auc": round(float(average_precision_score(y, oof)), 4),
            "oof_f1_0_5": round(float(f1_score(y, pred, zero_division=0)), 4),
            "oof_iou_0_5": round(float(jaccard_score(y, pred, zero_division=0)), 4),
            "oof_brier": round(float(brier_score_loss(y, oof)), 4),
            "oof_ece_5bin": round(ece_score(y, oof, 5), 4),
            "fold_roc_mean_std": [round(float(np.mean([d["roc_auc"] for d in folds])), 4), round(float(np.std([d["roc_auc"] for d in folds], ddof=1)), 4)],
            "fold_brier_mean_std": [round(float(np.mean([d["brier"] for d in folds])), 4), round(float(np.std([d["brier"] for d in folds], ddof=1)), 4)],
        }

    entry = {
        "features": cols,
        "lgbm": pack(oof_lgb, f_lgb),
        "logistic": pack(oof_lr, f_lr),
    }

    if shap_folds:
        mat = np.vstack(shap_folds)
        sdf = pd.DataFrame({
            "feature": cols,
            "mean_abs_shap": mat.mean(axis=0),
            "std_abs_shap": mat.std(axis=0, ddof=1),
        }).sort_values("mean_abs_shap", ascending=False)
        sdf.to_csv(OUT_DIR / f"shap_phase5_{name}.csv", index=False)
        entry["shap_stability_spearman"] = mean_pairwise_spearman(shap_folds)
        entry["shap_top_features"] = sdf.round(5).to_dict(orient="records")

    results[name] = entry

out_payload = {
    "scope": "PHASE5_HAND_TRUE_TWI_5BLOCK_SPATIAL_CV",
    "finite_pixels_sampled": int(len(y)),
    "prior_brier": round(float(brier_score_loss(y, np.full_like(y, y.mean(), dtype=float))), 4),
    "hydrology_sanity": sanity,
    "benchmarks": results,
}
out_json = OUT_DIR / "phase5_hand_cv_xai.json"
out_json.write_text(json.dumps(out_payload, indent=2), encoding="utf-8")
print(json.dumps(out_payload, indent=2))
