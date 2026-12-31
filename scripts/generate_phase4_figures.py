"""Generate 300-DPI Phase 4 thesis figures from verified HydraXAI artifacts."""
import hashlib
import json
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
from sklearn.calibration import calibration_curve
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    precision_recall_curve,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
import lightgbm as lgb

warnings.filterwarnings("ignore", category=UserWarning)

ROOT = Path(".")
FIG_DIR = ROOT / "publication/figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.titleweight": "bold",
    "axes.labelsize": 10,
    "legend.fontsize": 8.5,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "axes.spines.top": False,
    "axes.spines.right": False,
})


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


def build_fig1_corridor_qa():
    """Figure 1: Conditioned EPSG:32643 DEM, 6x6 spatial-CV grid, and QA-clean vs removed SAR pixels."""
    dem_p = ROOT / "outputs/terrain_phase4/dem_32643_conditioned_poc.tif"
    raw_lbl_p = ROOT / "outputs/phase4_reference_labels/sar_labels_32643_dem_grid.tif"
    clean_lbl_p = ROOT / "outputs/phase4_reference_labels/sar_labels_32643_qa_clean.tif"
    qa_p = ROOT / "outputs/phase4_reference_labels/sar_layover_shadow_qa_local.json"
    qa = json.loads(qa_p.read_text(encoding="utf-8"))

    with rasterio.open(dem_p) as d:
        elev = d.read(1).astype(np.float32)
        transform = d.transform
        bounds = d.bounds
        nodata = d.nodata
    with rasterio.open(raw_lbl_p) as r:
        raw_lbl = r.read(1)
    with rasterio.open(clean_lbl_p) as c:
        clean_lbl = c.read(1)

    valid_dem = np.isfinite(elev) & (elev > 0)
    if nodata is not None:
        valid_dem &= (elev != nodata)
    elev_plot = np.where(valid_dem, elev, np.nan)

    H, W = elev.shape
    step = max(1, max(H, W) // 1200)
    extent_km = [
        bounds.left / 1000.0,
        bounds.right / 1000.0,
        bounds.bottom / 1000.0,
        bounds.top / 1000.0,
    ]

    clean_pos_rc = np.argwhere(clean_lbl == 1)
    removed_pos_rc = np.argwhere((raw_lbl == 1) & (clean_lbl != 1))

    def rc_to_km(rc):
        if len(rc) == 0:
            return np.array([]), np.array([])
        xs = (transform.c + (rc[:, 1] + 0.5) * transform.a) / 1000.0
        ys = (transform.f + (rc[:, 0] + 0.5) * transform.e) / 1000.0
        return xs, ys

    cx, cy = rc_to_km(clean_pos_rc)
    rx, ry = rc_to_km(removed_pos_rc)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.4), gridspec_kw={"width_ratios": [1.35, 1.0]})

    # Panel A: Full DEM + 6x6 spatial-block grid + SAR pixels
    im = ax1.imshow(elev_plot[::step, ::step], extent=extent_km, cmap="terrain", origin="upper", alpha=0.88)
    cbar = fig.colorbar(im, ax=ax1, fraction=0.042, pad=0.02)
    cbar.set_label("Conditioned Elevation (m, EPSG:32643)")

    # 6x6 spatial block grid lines
    for i in range(1, 6):
        gx = extent_km[0] + i * (extent_km[1] - extent_km[0]) / 6.0
        gy = extent_km[2] + i * (extent_km[3] - extent_km[2]) / 6.0
        ax1.axvline(gx, color="#222222", lw=0.6, ls="--", alpha=0.55)
        ax1.axhline(gy, color="#222222", lw=0.6, ls="--", alpha=0.55)

    ax1.scatter(cx, cy, s=0.35, c="#0057b8", alpha=0.75, label=f"QA-clean SAR flood (n={len(cx):,})", rasterized=True)
    ax1.scatter(rx, ry, s=1.2, c="#d62728", alpha=0.95, label=f"QA-removed layover/JRC (n={len(rx):,})", rasterized=True)
    ax1.set_title("A. Kullu–Manali DEM, Spatial-CV Blocks & July 2023 SAR")
    ax1.set_xlabel("UTM Zone 43N Easting (km)")
    ax1.set_ylabel("UTM Zone 43N Northing (km)")
    ax1.legend(loc="lower left", frameon=True, framealpha=0.9, markerscale=6)

    # Panel B: Zoomed corridor on densest flood cluster (25th-75th pct + margin)
    x_lo, x_hi = np.percentile(cx, [15, 85])
    y_lo, y_hi = np.percentile(cy, [15, 85])
    pad_x = max(2.0, (x_hi - x_lo) * 0.25)
    pad_y = max(2.0, (y_hi - y_lo) * 0.25)

    ax2.imshow(elev_plot[::step, ::step], extent=extent_km, cmap="Greys", origin="upper", alpha=0.55)
    ax2.scatter(cx, cy, s=1.2, c="#0057b8", alpha=0.75, label="QA-clean positive", rasterized=True)
    ax2.scatter(rx, ry, s=4.0, c="#d62728", alpha=0.95, label="Removed (layover/shadow or JRC)", rasterized=True)
    ax2.set_xlim(x_lo - pad_x, x_hi + pad_x)
    ax2.set_ylim(y_lo - pad_y, y_hi + pad_y)
    ax2.set_title("B. Valley-Floor Zoom: Layover/Shadow & JRC QA Audit")
    ax2.set_xlabel("UTM Zone 43N Easting (km)")
    ax2.set_ylabel("UTM Zone 43N Northing (km)")
    ax2.legend(loc="upper right", frameon=True, framealpha=0.9, markerscale=3)

    qa_box = (
        f"Raw SAR positives: {qa['orig_positive_pixels']:,}\n"
        f"Layover/shadow removed: {qa['positives_in_layover_or_shadow']:,} ({qa['positives_in_layover_or_shadow_pct']}%)\n"
        f"JRC perm. water removed: {qa['positives_in_jrc_perm_water']:,} ({qa['positives_in_jrc_perm_water_pct']}%)\n"
        f"QA-clean positives: {qa['clean_positive_pixels']:,}\n"
        f"Buffered negatives (~300 m): {qa['clean_negative_pixels']:,}"
    )
    ax2.text(
        0.03, 0.03, qa_box, transform=ax2.transAxes, fontsize=8,
        verticalalignment="bottom", bbox=dict(boxstyle="round,pad=0.4", facecolor="white", alpha=0.92, edgecolor="#888888")
    )

    fig.tight_layout()
    out = FIG_DIR / "fig1_corridor_qa_blocks.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def build_fig2_models_calibration():
    """Figure 2: 5-block spatial CV ROC, Precision-Recall, and 5-bin calibration curves."""
    dem_p = ROOT / "outputs/terrain_phase4/dem_32643_conditioned_poc.tif"
    lbl_p = ROOT / "outputs/phase4_reference_labels/sar_labels_32643_qa_clean.tif"

    with rasterio.open(dem_p) as d:
        elev = d.read(1).astype(np.float32)
        res_x, res_y = float(abs(d.transform.a)), float(abs(d.transform.e))
        nodata = d.nodata
    with rasterio.open(lbl_p) as l:
        lbl = l.read(1)

    valid = np.isin(lbl, [0, 1]) & np.isfinite(elev) & (elev > 0)
    if nodata is not None:
        valid &= (elev != nodata)

    gy, gx = np.gradient(elev, res_y, res_x)
    slope_deg = np.degrees(np.arctan(np.hypot(gx, gy))).astype(np.float32)
    p5, p95 = np.nanpercentile(elev[valid], [5, 95])
    elev_norm = ((elev - p5) / max(1e-6, p95 - p5)).astype(np.float32)
    wet_proxy = np.log1p(
        1.0 / np.maximum(np.tan(np.radians(np.clip(slope_deg, 0.1, 80.0))), 1e-3)
    ).astype(np.float32)
    valid &= np.isfinite(slope_deg) & np.isfinite(wet_proxy) & np.isfinite(elev_norm)

    H, W = lbl.shape
    rr, cc = np.indices((H, W))
    block_id = ((rr * 6) // H) * 6 + ((cc * 6) // W)

    rng = np.random.default_rng(42)
    pos_idx = rng.choice(np.flatnonzero(valid & (lbl == 1)), size=min(25000, int((valid & (lbl == 1)).sum())), replace=False)
    neg_idx = rng.choice(np.flatnonzero(valid & (lbl == 0)), size=min(75000, int((valid & (lbl == 0)).sum())), replace=False)
    sel = np.concatenate([pos_idx, neg_idx])
    rng.shuffle(sel)

    y = lbl.ravel()[sel].astype(int)
    groups = block_id.ravel()[sel]
    X = pd.DataFrame({
        "elev_m": elev.ravel()[sel],
        "slope_deg": slope_deg.ravel()[sel],
        "local_slope_wetness_proxy": wet_proxy.ravel()[sel],
        "elev_norm": elev_norm.ravel()[sel],
    })

    gkf = GroupKFold(n_splits=5)
    preds = {
        "LGBM (Full Terrain)": np.zeros(len(y)),
        "Logistic Reg. (Full Terrain)": np.zeros(len(y)),
        "LGBM (Elev-Only Ablation)": np.zeros(len(y)),
        "Logistic Reg. (Elev-Only)": np.zeros(len(y)),
    }

    for tr, va in gkf.split(X, y, groups):
        m1 = lgb.LGBMClassifier(n_estimators=150, learning_rate=0.05, num_leaves=31, random_state=42, verbose=-1)
        m1.fit(X.iloc[tr], y[tr])
        preds["LGBM (Full Terrain)"][va] = m1.predict_proba(X.iloc[va])[:, 1]

        m2 = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, random_state=42))
        m2.fit(X.iloc[tr], y[tr])
        preds["Logistic Reg. (Full Terrain)"][va] = m2.predict_proba(X.iloc[va])[:, 1]

        m3 = lgb.LGBMClassifier(n_estimators=150, learning_rate=0.05, num_leaves=31, random_state=42, verbose=-1)
        m3.fit(X.iloc[tr][["elev_m"]], y[tr])
        preds["LGBM (Elev-Only Ablation)"][va] = m3.predict_proba(X.iloc[va][["elev_m"]])[:, 1]

        m4 = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, random_state=42))
        m4.fit(X.iloc[tr][["elev_m"]], y[tr])
        preds["Logistic Reg. (Elev-Only)"][va] = m4.predict_proba(X.iloc[va][["elev_m"]])[:, 1]

    styles = {
        "LGBM (Full Terrain)": ("#0057b8", "-", 2.0),
        "Logistic Reg. (Full Terrain)": ("#ff7f0e", "--", 2.0),
        "LGBM (Elev-Only Ablation)": ("#2ca02c", "-.", 1.9),
        "Logistic Reg. (Elev-Only)": ("#d62728", ":", 1.9),
    }

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(14.5, 4.6))

    # Panel A: ROC
    ax1.plot([0, 1], [0, 1], color="#999999", ls="--", lw=1.0, label="Chance (0.500)")
    for name, p in preds.items():
        fpr, tpr, _ = roc_curve(y, p)
        auc = roc_auc_score(y, p)
        c, ls, lw = styles[name]
        ax1.plot(fpr, tpr, color=c, ls=ls, lw=lw, label=f"{name} ({auc:.3f})")
    ax1.set_title("A. ROC Curve (5-Block Spatial CV)")
    ax1.set_xlabel("False Positive Rate")
    ax1.set_ylabel("True Positive Rate")
    ax1.legend(loc="lower right", frameon=True, framealpha=0.9)
    ax1.grid(alpha=0.25)

    # Panel B: PR
    base_rate = y.mean()
    ax2.axhline(base_rate, color="#999999", ls="--", lw=1.0, label=f"Base rate ({base_rate:.2f})")
    for name, p in preds.items():
        prec, rec, _ = precision_recall_curve(y, p)
        ap = average_precision_score(y, p)
        c, ls, lw = styles[name]
        ax2.plot(rec, prec, color=c, ls=ls, lw=lw, label=f"{name} ({ap:.3f})")
    ax2.set_title("B. Precision–Recall Curve")
    ax2.set_xlabel("Recall")
    ax2.set_ylabel("Precision")
    ax2.legend(loc="lower left", frameon=True, framealpha=0.9)
    ax2.grid(alpha=0.25)

    # Panel C: 5-Bin Calibration / Reliability
    ax3.plot([0, 1], [0, 1], color="#999999", ls="--", lw=1.0, label="Perfect calibration")
    for name, p in preds.items():
        frac_pos, mean_pred = calibration_curve(y, p, n_bins=5, strategy="uniform")
        brier = brier_score_loss(y, p)
        ece = ece_score(y, p, 5)
        c, ls, lw = styles[name]
        ax3.plot(mean_pred, frac_pos, marker="o", ms=5, color=c, ls=ls, lw=lw, label=f"{name}\n(Brier={brier:.3f}, ECE={ece:.3f})")
    ax3.set_title("C. Reliability Diagram (5-Bin Calibration)")
    ax3.set_xlabel("Mean Predicted Probability")
    ax3.set_ylabel("Observed Positive Fraction")
    ax3.legend(loc="upper left", frameon=True, framealpha=0.9, fontsize=7.5)
    ax3.grid(alpha=0.25)

    fig.suptitle(
        "QA-Clean July 2023 Kullu SAR Benchmark (100,000 Finite Pixels, 5 Spatial Blocks): Linear vs. Non-Linear & Slope-Circularity Ablation",
        fontsize=11.5, fontweight="bold", y=1.02
    )
    fig.tight_layout()
    out = FIG_DIR / "fig2_models_calibration.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def build_fig3_grounded_xai():
    """Figure 3: Grounded TreeSHAP Mean |SHAP| +/- SD and Cross-Fold Spearman Rank Stability."""
    audit = json.loads((ROOT / "outputs/phase4_xai_audit/phase4_xai_baselines_audit.json").read_text(encoding="utf-8"))
    cat_df = pd.read_csv(ROOT / "outputs/phase4_xai_audit/shap_catalog_logo.csv").sort_values("mean_abs_shap", ascending=True)
    sar_df = pd.read_csv(ROOT / "outputs/phase4_xai_audit/shap_sar_qa_clean_5block.csv").sort_values("mean_abs_shap", ascending=True)

    cat_rho = audit["item2_item4_catalog_logo"]["shap_rank_stability_spearman"]
    sar_rho = audit["item2_item4_sar_qa_clean_5block"]["shap_rank_stability_spearman"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.8, 4.6))

    # Panel A: Catalog LOGO TreeSHAP
    y1 = np.arange(len(cat_df))
    ax1.barh(y1, cat_df["mean_abs_shap"], xerr=cat_df["std_abs_shap"], color="#1f77b4", alpha=0.88, capsize=4, ecolor="#333333")
    ax1.set_yticks(y1)
    ax1.set_yticklabels(cat_df["feature"])
    ax1.set_xlabel("Mean |SHAP| ± SD across 12 LOGO Folds (log-odds)")
    ax1.set_title("A. Event-Process Control (FF vs. Non-FF, n=120)")
    ax1.grid(axis="x", alpha=0.25)
    ax1.text(
        0.97, 0.08,
        f"Cross-fold rank stability:\nMean Spearman ρ = {cat_rho['mean_rho']:.3f}\nMin ρ = {cat_rho['min_rho']:.3f} ({cat_rho['n_pairs']} pairs)",
        transform=ax1.transAxes, ha="right", va="bottom", fontsize=8.5,
        bbox=dict(boxstyle="round,pad=0.4", facecolor="#f4f8fc", edgecolor="#1f77b4", alpha=0.95)
    )

    # Panel B: QA-Clean SAR 5-Block TreeSHAP
    y2 = np.arange(len(sar_df))
    colors_sar = ["#d95f02" if "slope" in f else "#4c72b0" for f in sar_df["feature"]]
    ax2.barh(y2, sar_df["mean_abs_shap"], xerr=sar_df["std_abs_shap"], color=colors_sar, alpha=0.88, capsize=4, ecolor="#333333")
    ax2.set_yticks(y2)
    ax2.set_yticklabels(sar_df["feature"])
    ax2.set_xlabel("Mean |SHAP| ± SD across 5 Spatial Blocks (log-odds)")
    ax2.set_title("B. QA-Clean SAR Spatial-Block Model (100k px)")
    ax2.grid(axis="x", alpha=0.25)
    ax2.text(
        0.97, 0.08,
        f"Cross-fold rank stability:\nMean Spearman ρ = {sar_rho['mean_rho']:.3f}\nMin ρ = {sar_rho['min_rho']:.3f} ({sar_rho['n_pairs']} pairs)\nOrange = slope-derived\n(upstream GEE filter caveat)",
        transform=ax2.transAxes, ha="right", va="bottom", fontsize=8.2,
        bbox=dict(boxstyle="round,pad=0.4", facecolor="#fff7f0", edgecolor="#d95f02", alpha=0.95)
    )

    fig.suptitle(
        "Grounded TreeSHAP Attribution & Cross-Fold Rank Stability (Associative, Non-Causal Audit)",
        fontsize=11.5, fontweight="bold", y=1.02
    )
    fig.tight_layout()
    out = FIG_DIR / "fig3_grounded_xai_stability.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def main():
    outputs = [
        build_fig1_corridor_qa(),
        build_fig2_models_calibration(),
        build_fig3_grounded_xai(),
    ]
    manifest = {}
    for p in outputs:
        manifest[p.name] = {
            "path": str(p).replace("\\", "/"),
            "bytes": p.stat().st_size,
            "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
        }
    manifest_p = FIG_DIR / "figures_manifest.json"
    manifest_p.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
