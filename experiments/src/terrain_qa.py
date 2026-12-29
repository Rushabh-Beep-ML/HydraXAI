"""Mosaic DEM tiles, reproject to EPSG:32643, derive slope/aspect, clip to boundary, report QA.

Raw tiles are only read. No flow routing: that needs hydrological conditioning first.
"""
from __future__ import annotations
import argparse, json
from pathlib import Path
import numpy as np
import rasterio
from rasterio.features import geometry_mask
from rasterio.merge import merge
from rasterio.transform import from_origin
from rasterio.warp import reproject, transform_geom, Resampling
from scipy.ndimage import binary_erosion
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
try:
    from experiments.src.ingest_srtm import derive_terrain
except ImportError:
    from ingest_srtm import derive_terrain

CRS, RES, BUFFER = "EPSG:32643", 30.0, 1000.0


def run(tiles: list[Path], boundary: Path, out: Path, boundary_crs: str | None = None) -> dict:
    gj = json.loads(boundary.read_text(encoding="utf-8"))
    declared = gj.get("crs", {}).get("properties", {}).get("name")
    src_crs = boundary_crs or declared
    if not src_crs:
        raise ValueError("Boundary CRS not declared in file; pass --boundary-crs explicitly.")
    feats = gj["features"] if gj.get("type") == "FeatureCollection" else [gj]
    geoms = [transform_geom(src_crs, CRS, f["geometry"]) for f in feats]
    pts = []
    def walk(c):
        if isinstance(c[0], (int, float)): pts.append(c[:2])
        else: [walk(x) for x in c]
    for g in geoms: walk(g["coordinates"])
    xy = np.array(pts)
    left, bottom = np.floor((xy.min(0) - BUFFER) / RES) * RES
    right, top = np.ceil((xy.max(0) + BUFFER) / RES) * RES
    width, height = int((right - left) / RES), int((top - bottom) / RES)
    transform = from_origin(left, top, RES, RES)

    sources = [rasterio.open(t) for t in tiles]
    try:
        if len({s.crs for s in sources}) != 1:
            raise ValueError("DEM tiles have different CRS.")
        mosaic, m_transform = merge(sources, nodata=-32767, dtype="float32")
        tile_info = [{"file": t.name, "crs": str(s.crs), "res": s.res, "bounds": list(s.bounds), "nodata": s.nodata}
                     for t, s in zip(tiles, sources)]
        crs = sources[0].crs
    finally:
        [s.close() for s in sources]
    dem = np.full((height, width), np.nan, "float32")
    reproject(mosaic[0], dem, src_transform=m_transform, src_crs=crs, src_nodata=-32767,
              dst_transform=transform, dst_crs=CRS, dst_nodata=np.nan, resampling=Resampling.bilinear)
    slope, aspect, valid = derive_terrain(dem, RES)
    # A derivative is trustworthy only where the whole 3x3 neighbourhood is valid.
    core = binary_erosion(valid, np.ones((3, 3)))
    inside = geometry_mask(geoms, (height, width), transform, invert=True)
    layers = {"elevation_m": np.where(inside & valid, dem, np.nan),
              "slope_deg": np.where(inside & core, np.degrees(slope), np.nan),
              "aspect_deg": np.where(inside & core & (slope > 0), aspect, np.nan)}
    out.mkdir(parents=True, exist_ok=True)
    profile = dict(driver="GTiff", height=height, width=width, count=1, dtype="float32", crs=CRS,
                   transform=transform, nodata=-9999.0, compress="deflate")
    extent = (left, right, bottom, top)
    maps = {**layers, "valid_coverage": np.where(inside, valid.astype("float32"), np.nan)}
    for name, arr in maps.items():
        with rasterio.open(out / f"{name}.tif", "w", **profile) as d:
            d.write(np.where(np.isfinite(arr), arr, -9999).astype("float32"), 1)
        fig, ax = plt.subplots(figsize=(8, 8))
        im = ax.imshow(arr, extent=extent, cmap="twilight" if name == "aspect_deg" else "viridis")
        fig.colorbar(im, ax=ax, shrink=0.7); ax.set_title(f"{name} (EPSG:32643)")
        fig.savefig(out / f"{name}.png", dpi=200, bbox_inches="tight"); plt.close(fig)
    elev = layers["elevation_m"][np.isfinite(layers["elevation_m"])]
    n_in, n_ok = int(inside.sum()), int(elev.size)
    qa = {"tiles": tile_info, "analysis_crs": CRS, "resolution_m": RES, "boundary_crs": src_crs,
          "boundary_area_km2": n_in * RES * RES / 1e6, "pixels_inside": n_in, "valid_pixels": n_ok,
          "nodata_percent_inside": 100 * (1 - n_ok / n_in) if n_in else None,
          "elevation_min_m": float(elev.min()) if n_ok else None,
          "elevation_max_m": float(elev.max()) if n_ok else None,
          "resampling": "bilinear", "hydrology": "not computed (DEM not conditioned)"}
    (out / "dem_qa.json").write_text(json.dumps(qa, indent=2))
    return qa


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--tiles", type=Path, nargs="+", required=True)
    p.add_argument("--boundary", type=Path, required=True, help="GeoJSON")
    p.add_argument("--boundary-crs")
    p.add_argument("--out-dir", type=Path, default=Path("data/processed/terrain_qa"))
    a = p.parse_args()
    print(json.dumps(run(a.tiles, a.boundary, a.out_dir, a.boundary_crs), indent=2))


if __name__ == "__main__":
    main()
