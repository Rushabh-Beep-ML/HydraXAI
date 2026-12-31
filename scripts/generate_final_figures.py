"""Regenerate final 300-DPI figures (Fig 2 & Fig 3) incorporating Phase 5 HAND + true D8 TWI."""
import hashlib
import json
import warnings
from pathlib import Path

import lightgbm as lgb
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

warnings.filterwarnings("ignore", category=UserWarning)

ROOT = Path(".")
FIG_DIR = ROOT / "publication/figures"
P5_DIR = ROOT / "outputs/phase5_hydrology"
P4_XAI = ROOT / "outputs/phase4_xai_audit"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.titlesize": 10.8,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.8,
    "legend.fontsize": 8.0,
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


def build_fig2_phase5_curves():
    dem_p = ROOT / "outputs/terrain_phase4/dem_32643_conditioned_poc.tif"
    lbl_p = ROOT / "outputs/phase4_reference_labels/sar_labels_32643_qa_clean.tif"
    hand_p = P5_DIR / "hand_m_32643.tif"
    twi_p = P5_DIR / "twi_true_32643.tif"
    slope_p = P5_DIR / "slope_wbt_deg.tif"

    with rasterio.open(dem_p) as d, rasterio.open(hand_p) as h, rasterio.open(twi_p) as t, rasterio.open(slope_p) as s, rasterio.open(lbl_p) as l:
        elev = d.read(1).astype(np.float32)
        d_nd = d.nodata
        hand = h.read(1).astype(np.float32)
        h_nd = h.nodata
        twi = t.read(1).astype(np.float32)
        t_nd = t.nodata
        slope = s.read(1).astype(np.float32)
        s_nd = s.nodata
        lbl = l.read(1)

    valid = np.isin(lbl, [0, 1]) & np.isfinite(elev) & (elev > 0)
    valid &= np.isfinite(hand) & (hand >= 0) & (hand < 5000)
    valid &= np.isfinite(twi) & (twi > -50) & (twi < 50)
    valid &= np.isfinite(slope) & (slope >= 0) & (slope <= 90)
    for arr, nd in [(elev, d_nd), (hand, h_nd), (twi, t_nd), (slope, s_nd)]:
        if nd is not None:
            valid &= (arr != nd)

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
        "hand_m": hand.ravel()[sel],
        "twi_true": twi.ravel()[sel],
        "elev_m": elev.ravel()[sel],
        "slope_deg": slope.ravel()[sel],
    })

    configs = [
        ("LGBM: Full Hydro + Slope", ["hand_m", "twi_true", "elev_m", "slope_deg"], "lgb", "#0057b8", "-", 2.1),
        ("LGBM: HAND + TWI + Elev", ["hand_m", "twi_true", "elev_m"], "lgb", "#2ca02c", "--", 2.0),
        ("LGBM: HAND Only (Zero Slope)", ["hand_m"], "lgb", "#9467bd", "-.", 2.0),
        ("Logistic: HAND Only (Zero Slope)", ["hand_m"], "lr", "#ff7f0e", ":", 2.0),
        ("LGBM: Elev Only (Phase 4 Baseline)", ["elev_m"], "lgb", "#d62728", ":", 1.8),
    ]

    gkf = GroupKFold(n_splits=5)
    preds = {c[0]: np.zeros(len(y)) for c in configs}
    for tr, va in gkf.split(X, y, groups):
        for label, cols, kind, *_ in configs:
            if kind == "lgb":
                m = lgb.LGBMClassifier(n_estimators=150, learning_rate=0.05, num_leaves=31, random_state=42, verbose=-1)
            else:
                m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, random_state=42))
            m.fit(X.iloc[tr][cols], y[tr])
            preds[label][va] = m.predict_proba(X.iloc[va][cols])[:, 1]

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(15.0, 4.7))

    ax1.plot([0, 1], [0, 1], color="#999999", ls="--", lw=1.0, label="Chance (0.500)")
    for label, _, _, col, ls, lw in configs:
        p = preds[label]
        fpr, tpr, _ = roc_curve(y, p)
        ax1.plot(fpr, tpr, color=col, ls=ls, lw=lw, label=f"{label} ({roc_auc_score(y, p):.3f})")
    ax1.set_title("A. ROC Curve (5-Block Spatial CV)")
    ax1.set_xlabel("False Positive Rate")
    ax1.set_ylabel("True Positive Rate")
    ax1.legend(loc="lower right", frameon=True, framealpha=0.92, fontsize=7.4)
    ax1.grid(alpha=0.25)

    base = y.mean()
    ax2.axhline(base, color="#999999", ls="--", lw=1.0, label=f"Base rate ({base:.2f})")
    for label, _, _, col, ls, lw in configs:
        p = preds[label]
        prec, rec, _ = precision_recall_curve(y, p)
        ax2.plot(rec, prec, color=col, ls=ls, lw=lw, label=f"{label} ({average_precision_score(y, p):.3f})")
    ax2.set_title("B. Precision–Recall Curve")
    ax2.set_xlabel("Recall")
    ax2.set_ylabel("Precision")
    ax2.legend(loc="lower left", frameon=True, framealpha=0.92, fontsize=7.4)
    ax2.grid(alpha=0.25)

    ax3.plot([0, 1], [0, 1], color="#999999", ls="--", lw=1.0, label="Perfect calibration")
    for label, _, _, col, ls, lw in configs:
        p = preds[label]
        fp, mp = calibration_curve(y, p, n_bins=5, strategy="uniform")
        ax3.plot(mp, fp, marker="o", ms=4.5, color=col, ls=ls, lw=lw,
                 label=f"{label}\n(Brier={brier_score_loss(y, p):.3f}, ECE={ece_score(y, p, 5):.3f})")
    ax3.set_title("C. Reliability Diagram (5-Bin Calibration)")
    ax3.set_xlabel("Mean Predicted Probability")
    ax3.set_ylabel("Observed Positive Fraction")
    ax3.legend(loc="upper left", frameon=True, framealpha=0.92, fontsize=6.9)
    ax3.grid(alpha=0.25)

    fig.suptitle(
        "HydraXAI Final Benchmark (100k Finite Pixels, 5 Spatial Blocks): Non-Circular HAND Recovery vs. Slope-Masked Full Hydrology",
        fontsize=11.3, fontweight="bold", y=1.02
    )
    fig.tight_layout()
    out = FIG_DIR / "fig2_models_calibration.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)


def build_fig3_phase5_xai():
    p4 = json.loads((P4_XAI / "phase4_xai_baselines_audit.json").read_text(encoding="utf-8"))
    p5 = json.loads((P5_DIR / "phase5_hand_cv_xai.json").read_text(encoding="utf-8"))

    cat_df = pd.read_csv(P4_XAI / "shap_catalog_logo.csv").sort_values("mean_abs_shap", ascending=True)
    h_df = pd.read_csv(P5_DIR / "shap_phase5_hand_twi_elev.csv").sort_values("mean_abs_shap", ascending=True)
    f_df = pd.read_csv(P5_DIR / "shap_phase5_full_hydro_slope.csv").sort_values("mean_abs_shap", ascending=True)

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(15.5, 4.5))

    # Panel A: Catalog LOGO
    ax1.barh(np.arange(len(cat_df)), cat_df["mean_abs_shap"], xerr=cat_df["std_abs_shap"], color="#1f77b4", alpha=0.88, capsize=4)
    ax1.set_yticks(np.arange(len(cat_df)))
    ax1.set_yticklabels(cat_df["feature"])
    ax1.set_xlabel("Mean |SHAP| ± SD (12 LOGO folds)")
    ax1.set_title("A. Event-Process Control (FF vs. Other)")
    ax1.grid(axis="x", alpha=0.25)
    c_rho = p4["item2_item4_catalog_logo"]["shap_rank_stability_spearman"]
    ax1.text(0.96, 0.08, f"Mean ρ = {c_rho['mean_rho']:.3f}\nMin ρ = {c_rho['min_rho']:.3f}",
             transform=ax1.transAxes, ha="right", va="bottom", fontsize=8.3,
             bbox=dict(boxstyle="round,pad=0.35", facecolor="#f4f8fc", edgecolor="#1f77b4"))

    # Panel B: Non-Circular HAND + True TWI + Elev
    ax2.barh(np.arange(len(h_df)), h_df["mean_abs_shap"], xerr=h_df["std_abs_shap"], color="#2ca02c", alpha=0.88, capsize=4)
    ax2.set_yticks(np.arange(len(h_df)))
    ax2.set_yticklabels(h_df["feature"])
    ax2.set_xlabel("Mean |SHAP| ± SD (5 spatial blocks)")
    ax2.set_title("B. Hydro-Conditioned (HAND + TWI + Elev)")
    ax2.grid(axis="x", alpha=0.25)
    h_rho = p5["benchmarks"]["hand_twi_elev"]["shap_stability_spearman"]
    ax2.text(0.96, 0.08, f"Mean ρ = {h_rho['mean_rho']:.3f}\nMin ρ = {h_rho['min_rho']:.3f}\n(10/10 block pairs)",
             transform=ax2.transAxes, ha="right", va="bottom", fontsize=8.3,
             bbox=dict(boxstyle="round,pad=0.35", facecolor="#f3fbf3", edgecolor="#2ca02c"))

    # Panel C: Full Hydro + Slope (Circularity Diagnostic)
    cols_c = ["#d95f02" if f == "slope_deg" else "#4c72b0" for f in f_df["feature"]]
    ax3.barh(np.arange(len(f_df)), f_df["mean_abs_shap"], xerr=f_df["std_abs_shap"], color=cols_c, alpha=0.88, capsize=4)
    ax3.set_yticks(np.arange(len(f_df)))
    ax3.set_yticklabels(f_df["feature"])
    ax3.set_xlabel("Mean |SHAP| ± SD (5 spatial blocks)")
    ax3.set_title("C. Full Hydro + Slope (Circularity Audit)")
    ax3.grid(axis="x", alpha=0.25)
    f_rho = p5["benchmarks"]["full_hydro_slope"]["shap_stability_spearman"]
    ax3.text(0.96, 0.08, f"Mean ρ = {f_rho['mean_rho']:.3f}\nMin ρ = {f_rho['min_rho']:.3f}\nOrange = slope_deg\n(GEE filter caveat)",
             transform=ax3.transAxes, ha="right", va="bottom", fontsize=8.1,
             bbox=dict(boxstyle="round,pad=0.35", facecolor="#fff7f0", edgecolor="#d95f02"))

    fig.suptitle(
        "Grounded TreeSHAP Attribution & Cross-Fold Rank Stability (Associative, Non-Causal Audit)",
        fontsize=11.3, fontweight="bold", y=1.02
    )
    fig.tight_layout()
    out = FIG_DIR / "fig3_grounded_xai_stability.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)


def main():
    build_fig2_phase5_curves()
    build_fig3_phase5_xai()
    manifest = {}
    for p in sorted(FIG_DIR.glob("fig*.png")):
        manifest[p.name] = {
            "path": str(p).replace("\\", "/"),
            "bytes": p.stat().st_size,
            "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
        }
    (FIG_DIR / "figures_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
