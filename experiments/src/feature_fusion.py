"""Fuse georeferenced predictor rasters and an independent flood-reference raster.

No target is synthesized. The flood-reference raster must be independently produced
from documented flood observations/inventory, with 1=event/affected and 0=valid
non-event/reference. Unknown cells must be NoData, not silently assigned zero.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import rasterio

PREDICTORS = {
    "slope_rad": "slope_rad.tif",
    "twi": "twi.tif",
    "snow_cover": "snow_cover.tif",
    "precipitation": "precipitation.tif",
}


def _read(path: Path):
    with rasterio.open(path) as src:
        if src.crs is None:
            raise ValueError(f"Missing CRS: {path}")
        arr = src.read(1, masked=True).filled(np.nan).astype("float64")
        return arr, src.transform, src.crs, src.width, src.height


def fuse(raster_dir: Path, labels_path: Path, output_csv: Path):
    layers = {}
    reference = None
    for name, filename in PREDICTORS.items():
        path = raster_dir / filename
        if not path.exists():
            raise FileNotFoundError(f"Required predictor missing: {path}")
        arr, transform, crs, width, height = _read(path)
        signature = (transform, crs, width, height)
        if reference is None:
            reference = signature
        elif signature != reference:
            raise ValueError(f"Raster grid mismatch for {path}; align all rasters before fusion.")
        layers[name] = arr
    labels, transform, crs, width, height = _read(labels_path)
    if (transform, crs, width, height) != reference:
        raise ValueError("Flood-reference raster must exactly match predictor grid.")
    if not np.isin(labels[np.isfinite(labels)], [0, 1]).all():
        raise ValueError("Flood-reference raster must contain only 0, 1 and NoData.")
    valid = np.isfinite(labels)
    for arr in layers.values():
        valid &= np.isfinite(arr)
    rows, cols = np.where(valid)
    xs, ys = rasterio.transform.xy(transform, rows, cols, offset="center")
    df = pd.DataFrame({name: arr[valid] for name, arr in layers.items()})
    df.insert(0, "longitude_or_x", np.asarray(xs))
    df.insert(1, "latitude_or_y", np.asarray(ys))
    df["flood_event"] = labels[valid].astype("int8")
    if df.empty or df.flood_event.nunique() != 2:
        raise ValueError("Fused data must contain both independently labelled classes.")
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_csv, index=False)
    print(f"Saved {len(df):,} labelled pixels to {output_csv}")
    print("Class counts:", df.flood_event.value_counts().sort_index().to_dict())
    return df


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--raster-dir", type=Path, required=True)
    p.add_argument("--labels", type=Path, required=True)
    p.add_argument("--output", type=Path, default=Path("data/processed/fused/training_table.csv"))
    a = p.parse_args()
    fuse(a.raster_dir, a.labels, a.output)

if __name__ == "__main__":
    main()
