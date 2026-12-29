"""Train and spatially evaluate HydraXAI only on independent flood-reference labels.

This command intentionally fails when labelled empirical data are unavailable. It
never creates proxy features, proxy labels, or fabricated evaluation scores.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
import lightgbm as lgb
from sklearn.metrics import roc_auc_score, average_precision_score, f1_score, precision_score, recall_score, accuracy_score
from spatial_validation import spatial_splits

FEATURES = ["slope_rad", "twi", "snow_cover", "precipitation"]
TARGET = "flood_event"
XCOL, YCOL = "longitude_or_x", "latitude_or_y"


def run(data_path: Path, output_dir: Path, n_splits: int, block_size: float, buffer_distance: float = 0.0):
    if not data_path.exists():
        raise FileNotFoundError(f"Empirical labelled table not found: {data_path}. No synthetic fallback is permitted.")
    df = pd.read_csv(data_path)
    required = FEATURES + [TARGET, XCOL, YCOL]
    missing = sorted(set(required) - set(df.columns))
    if missing:
        raise ValueError(f"Training table missing required columns: {missing}")
    df = df.dropna(subset=required).copy()
    if not set(df[TARGET].unique()).issubset({0, 1}) or df[TARGET].nunique() != 2:
        raise ValueError("flood_event must contain both binary classes 0 and 1 from independent reference data.")
    if len(df) < n_splits * 10:
        raise ValueError("Insufficient labelled observations for requested spatial cross-validation.")
    if not np.isfinite(df[FEATURES + [XCOL, YCOL]].to_numpy(dtype=float)).all():
        raise ValueError("Non-finite predictor/coordinate values found.")
    params = dict(objective="binary", n_estimators=400, learning_rate=0.04, num_leaves=15,
                  max_depth=5, min_child_samples=30, subsample=0.8, subsample_freq=1, colsample_bytree=0.8,
                  reg_lambda=1.0, class_weight="balanced", random_state=42, n_jobs=-1, verbosity=-1)
    output_dir.mkdir(parents=True, exist_ok=True)
    records, models = [], []
    for fold, train_idx, test_idx in spatial_splits(
        df, XCOL, YCOL, TARGET, n_splits, block_size, buffer_distance=buffer_distance
    ):
        train, test = df.iloc[train_idx], df.iloc[test_idx]
        model = lgb.LGBMClassifier(**params)
        model.fit(train[FEATURES], train[TARGET])
        prob = model.predict_proba(test[FEATURES])[:, 1]
        pred = (prob >= 0.5).astype(int)
        metrics = {
            "fold": fold, "n_train": len(train), "n_test": len(test),
            "roc_auc": float(roc_auc_score(test[TARGET], prob)),
            "average_precision": float(average_precision_score(test[TARGET], prob)),
            "f1": float(f1_score(test[TARGET], pred, zero_division=0)),
            "precision": float(precision_score(test[TARGET], pred, zero_division=0)),
            "recall": float(recall_score(test[TARGET], pred, zero_division=0)),
            "accuracy": float(accuracy_score(test[TARGET], pred)),
        }
        records.append(metrics)
        models.append((len(train), model))
        print(f"Fold {fold}: ROC-AUC={metrics['roc_auc']:.4f}; AP={metrics['average_precision']:.4f}; F1={metrics['f1']:.4f}")
    results = pd.DataFrame(records)
    results.to_csv(output_dir / "spatial_cv_metrics.csv", index=False)
    summary = {col: {"mean": float(results[col].mean()), "std": float(results[col].std(ddof=1))}
               for col in ["roc_auc", "average_precision", "f1", "precision", "recall", "accuracy"]}
    (output_dir / "metrics_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    # Refit final deployable model on all available labelled data after CV evaluation.
    final_model = lgb.LGBMClassifier(**params).fit(df[FEATURES], df[TARGET])
    final_model.booster_.save_model(str(output_dir / "hydraxai_lightgbm.txt"))
    (output_dir / "model_metadata.json").write_text(json.dumps({
        "features": FEATURES, "target": TARGET, "n_rows": len(df), "class_counts": df[TARGET].value_counts().to_dict(),
        "validation": "StratifiedGroupKFold on projected spatial blocks with conservative square-block exclusion buffer",
        "block_size_map_units": block_size,
        "buffer_distance_map_units": buffer_distance, "model_parameters": params,
        "label_provenance_required": "Independent flood event/inundation inventory; document source and temporal matching separately"
    }, indent=2), encoding="utf-8")
    print("Saved CV metrics and final model to", output_dir.resolve())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, default=Path("data/processed/fused/training_table.csv"))
    p.add_argument("--output-dir", type=Path, default=Path("experiments/outputs"))
    p.add_argument("--folds", type=int, default=5)
    p.add_argument("--block-size", type=float, default=5000.0, help="Spatial block width in projected CRS map units (metres)")
    p.add_argument("--buffer-distance", type=float, default=0.0, help="Conservative block exclusion buffer in projected map units (metres)")
    a = p.parse_args()
    run(a.data, a.output_dir, a.folds, a.block_size, a.buffer_distance)

if __name__ == "__main__":
    main()
