"""Align a real precipitation GeoTIFF to a reference grid.

Continuous precipitation values are bilinearly resampled for alignment only. This
changes the pixel grid, not the source product's effective observational resolution.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling


def align_precipitation(source_path: Path, reference_path: Path, output_path: Path):
    with rasterio.open(source_path) as src, rasterio.open(reference_path) as ref:
        if src.crs is None or ref.crs is None:
            raise ValueError("Source and reference rasters must have a CRS.")
        source = src.read(1, masked=True).filled(np.nan).astype("float32")
        aligned = np.full((ref.height, ref.width), np.nan, dtype="float32")
        reproject(source, aligned, src_transform=src.transform, src_crs=src.crs,
                  dst_transform=ref.transform, dst_crs=ref.crs, resampling=Resampling.bilinear,
                  src_nodata=np.nan, dst_nodata=np.nan)
        profile = ref.profile.copy()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    profile.update(driver="GTiff", count=1, dtype="float32", nodata=-9999.0, compress="deflate")
    with rasterio.open(output_path, "w", **profile) as dst:
        dst.write(np.where(np.isfinite(aligned), aligned, -9999.0).astype("float32"), 1)
    print(f"Wrote aligned precipitation raster: {output_path}")
    print("Note: resampling does not increase the source dataset's true spatial resolution.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--precip", required=True, type=Path)
    p.add_argument("--reference", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    a = p.parse_args()
    align_precipitation(a.precip, a.reference, a.output)

if __name__ == "__main__":
    main()
