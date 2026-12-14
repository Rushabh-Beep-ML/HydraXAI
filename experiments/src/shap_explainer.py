"""Explain a trained HydraXAI LightGBM model using real labelled input rows."""
from __future__ import annotations
import argparse
from pathlib import Path
import pandas as pd
import lightgbm as lgb
import shap
import matplotlib.pyplot as plt

FEATURES = ["slope_rad", "twi", "snow_cover", "precipitation"]


def explain(data_path: Path, model_path: Path, output_dir: Path, sample_size: int = 2000):
    if not data_path.exists() or not model_path.exists():
        raise FileNotFoundError("Both empirical training table and trained model are required. No synthetic fallback is permitted.")
    df = pd.read_csv(data_path)
    missing = sorted(set(FEATURES) - set(df.columns))
    if missing:
        raise ValueError(f"Missing SHAP features: {missing}")
    X = df[FEATURES].dropna()
    if X.empty:
        raise ValueError("No complete rows available for SHAP.")
    if len(X) > sample_size:
        X = X.sample(sample_size, random_state=42)
    model = lgb.Booster(model_file=str(model_path))
    explainer = shap.TreeExplainer(model)
    values = explainer.shap_values(X)
    if isinstance(values, list):
        values = values[-1]
    output_dir.mkdir(parents=True, exist_ok=True)
    plt.figure()
    shap.summary_plot(values, X, show=False)
    plt.tight_layout()
    plt.savefig(output_dir / "shap_summary.png", dpi=300, bbox_inches="tight")
    plt.close()
    importance = pd.DataFrame({"feature": FEATURES, "mean_abs_shap": abs(values).mean(axis=0)})
    importance.sort_values("mean_abs_shap", ascending=False).to_csv(output_dir / "shap_global_importance.csv", index=False)
    print("SHAP outputs saved to", output_dir.resolve())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, default=Path("data/processed/fused/training_table.csv"))
    p.add_argument("--model", type=Path, default=Path("experiments/outputs/hydraxai_lightgbm.txt"))
    p.add_argument("--output-dir", type=Path, default=Path("experiments/outputs/xai"))
    p.add_argument("--sample-size", type=int, default=2000)
    a = p.parse_args()
    explain(a.data, a.model, a.output_dir, a.sample_size)

if __name__ == "__main__":
    main()
