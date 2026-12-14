"""Derive terrain predictors from a real, projected DEM.

Input: a georeferenced DEM GeoTIFF in a projected CRS with horizontal units in metres.
Optional: a flow-accumulation raster aligned to the DEM, containing upstream-cell counts.
No synthetic terrain or synthetic flow accumulation is generated.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import rasterio
from rasterio.enums import Resampling


def _read(path: Path):
    with rasterio.open(path) as src:
        if src.crs is None or not src.crs.is_projected:
            raise ValueError(f"{path} must use a projected CRS with linear units.")
        if src.count < 1:
            raise ValueError(f"{path} contains no raster band.")
        arr = src.read(1, masked=True).astype("float64").filled(np.nan)
        profile = src.profile.copy()
        transform = src.transform
        # Reject non-square pixels because the derivative implementation assumes x/y spacing.
        xres, yres = abs(transform.a), abs(transform.e)
        if not np.isclose(xres, yres, rtol=1e-4):
            raise ValueError("DEM pixels must be square for this implementation.")
        units = (src.crs.linear_units or "").lower()
        if units not in {"metre", "meter", "metres", "meters"}:
            raise ValueError(f"DEM CRS units must be metres; found {src.crs.linear_units!r}.")
        return arr, profile, transform, xres


def derive_terrain(dem: np.ndarray, cell_size_m: float):
    valid = np.isfinite(dem)
    if valid.sum() < 9:
        raise ValueError("DEM has insufficient valid cells.")
    # Fill only for derivative calculation; retain the original validity mask on outputs.
    filled = dem.copy()
    if not valid.all():
        # Nearest valid value fill is deliberately local to derivative computation.
        from scipy.ndimage import distance_transform_edt
        indices = distance_transform_edt(~valid, return_distances=False, return_indices=True)
        filled[~valid] = filled[tuple(indices[:, ~valid])]
    dz_dy, dz_dx = np.gradient(filled, cell_size_m, cell_size_m)
    slope = np.arctan(np.hypot(dz_dx, dz_dy))
    aspect = (np.degrees(np.arctan2(-dz_dx, dz_dy)) + 360.0) % 360.0
    slope[~valid] = np.nan
    aspect[~valid] = np.nan
    return slope.astype("float32"), aspect.astype("float32"), valid


def derive_twi(slope_rad: np.ndarray, flow_accumulation: np.ndarray, cell_size_m: float):
    if slope_rad.shape != flow_accumulation.shape:
        raise ValueError("Flow accumulation raster must be aligned to the DEM (same shape, CRS and transform).")
    # Specific catchment area approximation for square cells: contributing-cell count * cell width.
    # Accumulation must be upstream-cell counts, not a random/proxy surface.
    valid = np.isfinite(slope_rad) & np.isfinite(flow_accumulation) & (flow_accumulation >= 0)
    beta = np.maximum(np.tan(slope_rad), 1e-6)
    specific_area = np.maximum((flow_accumulation + 1.0) * cell_size_m, 1e-6)
    twi = np.full(slope_rad.shape, np.nan, dtype="float32")
    twi[valid] = np.log(specific_area[valid] / beta[valid]).astype("float32")
    return twi


def _write(path: Path, arr: np.ndarray, profile: dict):
    profile.update(driver="GTiff", count=1, dtype="float32", nodata=-9999.0, compress="deflate")
    out = np.where(np.isfinite(arr), arr, -9999.0).astype("float32")
    path.parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(path, "w", **profile) as dst:
        dst.write(out, 1)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--dem", required=True, type=Path, help="Real SRTM/DEM GeoTIFF")
    p.add_argument("--out-dir", type=Path, default=Path("data/processed/terrain"))
    p.add_argument("--flow-accumulation", type=Path, help="Optional aligned upstream-cell-count raster")
    args = p.parse_args()
    dem, profile, _, cell = _read(args.dem)
    slope, aspect, _ = derive_terrain(dem, cell)
    _write(args.out_dir / "slope_rad.tif", slope, profile)
    _write(args.out_dir / "aspect_deg.tif", aspect, profile)
    if args.flow_accumulation:
        flow, flow_profile, flow_transform, _ = _read(args.flow_accumulation)
        with rasterio.open(args.dem) as ds:
            if flow_profile["crs"] != profile["crs"] or flow_profile["transform"] != profile["transform"] or flow.shape != dem.shape:
                raise ValueError("Flow accumulation must exactly match DEM CRS, transform and shape; reproject it first.")
        twi = derive_twi(slope, flow, cell)
        _write(args.out_dir / "twi.tif", twi, profile)
    else:
        print("TWI not produced: supply a hydrologically derived, aligned flow-accumulation raster.")
    print(f"Terrain derivatives written to {args.out_dir.resolve()}")

if __name__ == "__main__":
    main()
