from pathlib import Path
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
events_csv = ROOT / "data/raw/events_exact_date.csv"
anomaly_csv = ROOT / "data/processed/anomaly/event_rainfall_anomalies.csv"

required_phase2 = [events_csv, anomaly_csv]
missing_p2 = [str(p.relative_to(ROOT)) for p in required_phase2 if not p.exists()]
if missing_p2:
    print("FAIL_CLOSED: Missing Phase 2 prerequisites:", ", ".join(missing_p2))
    sys.exit(2)

# Candidate locations for currently unverified Phase 3 inputs
dem_candidates = list((ROOT / "data/raw").rglob("*dem*.tif")) + list((ROOT / "data/raw").rglob("*glo30*.tif"))
poly_candidates = (
    list((ROOT / "data/raw").rglob("*kullu*.shp"))
    + list((ROOT / "data/raw").rglob("*kullu*.geojson"))
    + list((ROOT / "data/raw").rglob("*kullu*.gpkg"))
    + list((ROOT / "data/raw").rglob("*catchment*.gpkg"))
    + list((ROOT / "data/raw").rglob("*catchment*.geojson"))
)
label_candidates = (
    list((ROOT / "data/raw").rglob("*inundation*"))
    + list((ROOT / "data/raw").rglob("*flood_labels*"))
)

blockers = []
if not dem_candidates:
    blockers.append("DEM GLO-30 tile (EPSG:32644)")
if not poly_candidates:
    blockers.append("Kullu-Manali catchment boundary")
if not label_candidates:
    blockers.append("independent flood-inundation labels")

an = pd.read_csv(anomaly_csv)
print(f"Phase 2 OK: anomaly_rows={len(an)}, missing_percentiles={int(an['percentile'].isna().sum())}")

if blockers:
    print("PHASE 3 GATE: BLOCKED — missing " + "; ".join(blockers))
    sys.exit(1)

print("PHASE 3 GATE: READY for manual terrain_qa & label audit.")