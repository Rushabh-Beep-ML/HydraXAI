"""Read-only inventory of HydraXAI data files under the folders you name."""
from __future__ import annotations
import argparse, hashlib, re
from pathlib import Path
import pandas as pd
import rasterio

SUFFIXES = {".tif", ".tiff", ".csv", ".xlsx", ".kmz", ".kml", ".geojson", ".shp", ".gpkg", ".parquet",
            ".geoparquet", ".json", ".py"}
KEYWORDS = re.compile(r"hydraxai|hiflo|chirps|copernicus|kullu|manali|subdistrict|[NS]\d{2}_?00_?[EW]\d{3}|N3[12].*E077", re.I)


def classify(name: str) -> str:
    n = name.lower()
    for key, label in (("manifest", "chirps_manifest"), ("chirps", "chirps"), ("hiflo", "hiflo_dat"),
                       ("copernicus", "dem"), ("e077", "dem"), ("kullu", "boundary_or_project"),
                       ("subdistrict", "boundary_or_project")):
        if key in n:
            return label
    return "other_hydraxai"


def scan(roots: list[Path]) -> pd.DataFrame:
    rows = []
    for root in roots:
        for f in root.rglob("*"):
            rel = str(f.relative_to(root.parent))
            if (not f.is_file() or f.suffix.lower() not in SUFFIXES or not KEYWORDS.search(rel)
                    or any(part in {".git", ".venv", "node_modules"} for part in f.parts)):
                continue
            rec = {"path": str(f), "format": f.suffix.lower(), "size_bytes": f.stat().st_size,
                   "identity_guess": classify(rel), "date_in_name": "", "crs": "", "usable": None, "problem": ""}
            m = re.search(r"(19|20)\d{2}[._-]\d{2}[._-]\d{2}", f.name)
            rec["date_in_name"] = m.group(0) if m else ""
            try:
                h = hashlib.sha256()
                with f.open("rb") as fh:
                    for block in iter(lambda: fh.read(1 << 20), b""):
                        h.update(block)
                rec["sha256"] = h.hexdigest()
                if rec["size_bytes"] == 0:
                    rec.update(usable=False, problem="empty file")
                elif f.suffix.lower() in {".tif", ".tiff"}:
                    with rasterio.open(f) as s:
                        s.checksum(1)  # reads every block
                        rec.update(crs=str(s.crs), usable=s.crs is not None)
            except Exception as exc:
                rec.update(usable=False, problem=str(exc))
            rows.append(rec)
    return pd.DataFrame(rows)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("roots", type=Path, nargs="+")
    p.add_argument("--output", type=Path, default=Path("data/processed/inventory.csv"))
    a = p.parse_args()
    bad = [str(r) for r in a.roots if not r.is_dir()]
    if bad:
        p.error(f"not a folder: {bad}")
    df = scan([r.resolve() for r in a.roots])
    a.output.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(a.output, index=False)
    print(f"{len(df)} files listed in {a.output}")


if __name__ == "__main__":
    main()
