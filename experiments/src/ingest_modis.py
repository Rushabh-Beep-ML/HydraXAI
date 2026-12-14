"""Quality-mask and align a real MODIS snow-cover GeoTIFF to a reference grid.

Provide a snow-cover raster and its documented QA raster. QA bit interpretation is
product/version-specific; this script requires the user to specify accepted QA values
rather than assuming a universal bit layout.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling


def process(snow_path: Path, qa_path: Path, reference_path: Path, output_path: Path, accepted_qa: set[int]):
    with rasterio.open(snow_path) as snow, rasterio.open(qa_path) as qa, rasterio.open(reference_path) as ref:
        if snow.crs is None or qa.crs is None or ref.crs is None:
            raise ValueError("All rasters must have a defined CRS.")
        snow_arr = snow.read(1, masked=True).filled(np.nan).astype("float32")
        qa_arr = qa.read(1, masked=True).filled(-9999).astype("int32")
        qa_on_snow = np.full(snow_arr.shape, -9999, dtype="int32")
        reproject(qa_arr, qa_on_snow, src_transform=qa.transform, src_crs=qa.crs,
                  dst_transform=snow.transform, dst_crs=snow.crs, resampling=Resampling.nearest,
                  src_nodata=-9999, dst_nodata=-9999)
        valid = np.isfinite(snow_arr) & np.isin(qa_on_snow, list(accepted_qa))
        masked = np.where(valid, snow_arr, np.nan).astype("float32")
        aligned = np.full((ref.height, ref.width), np.nan, dtype="float32")
        reproject(masked, aligned, src_transform=snow.transform, src_crs=snow.crs,
                  dst_transform=ref.transform, dst_crs=ref.crs, resampling=Resampling.nearest,
                  src_nodata=np.nan, dst_nodata=np.nan)
        profile = ref.profile.copy()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    profile.update(driver="GTiff", count=1, dtype="float32", nodata=-9999.0, compress="deflate")
    with rasterio.open(output_path, "w", **profile) as dst:
        dst.write(np.where(np.isfinite(aligned), aligned, -9999.0).astype("float32"), 1)
    print(f"Wrote {output_path}; valid aligned cells: {int(np.isfinite(aligned).sum())}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--snow", required=True, type=Path)
    p.add_argument("--qa", required=True, type=Path)
    p.add_argument("--reference", required=True, type=Path, help="Target-grid GeoTIFF, e.g. processed DEM")
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--accepted-qa", required=True, help="Comma-separated QA integer values accepted per product documentation")
    a = p.parse_args()
    accepted = {int(x.strip()) for x in a.accepted_qa.split(",")}
    process(a.snow, a.qa, a.reference, a.output, accepted)

if __name__ == "__main__":
    main()
