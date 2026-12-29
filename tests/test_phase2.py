"""Synthetic software tests; no real observations."""
import json
import numpy as np, pandas as pd, rasterio
from rasterio.transform import from_origin
from experiments.src import rainfall_anomaly as ra, terrain_qa
from hydraxai.inventory import scan


def _samples(req, value):
    rows = [(e.event_id, e.date - pd.Timedelta(days=k), value(e.date - pd.Timedelta(days=k)))
            for e in req.itertuples() for k in range(31)]
    return pd.DataFrame(rows, columns=["event_id", "date", "rain_mm"])


def test_anomaly_percentile_and_missing_reference():
    ev = pd.DataFrame({"event_id": ["a"], "date": [pd.Timestamp("2005-07-15")], "latitude": [32.], "longitude": [77.]})
    years = range(1991, 2021)
    req = ra.reference_requests(ev, years, 7)
    ref = _samples(req, lambda d: 1.0)
    obs = _samples(ev, lambda d: 5.0)
    res, _ = ra.anomalies(ev, obs, ref, years)
    assert (res.percentile == 100).all() and (res.reference_years == 29).all()
    assert res.set_index("window").anomaly_mm["antecedent_15d"] == 60
    ref.loc[ref.date.dt.year < 2012, "rain_mm"] = np.nan
    res, _ = ra.anomalies(ev, obs, ref, years)
    assert res.percentile.isna().all()


def test_terrain_and_inventory(tmp_path):
    tile = tmp_path / "chirps_fixture_N31_E077.tif"
    with rasterio.open(tile, "w", driver="GTiff", height=100, width=100, count=1, dtype="float32",
                       crs="EPSG:4326", transform=from_origin(77.0, 32.0, 0.001, 0.001)) as d:
        d.write(np.tile(np.arange(100, dtype="float32") * 10, (100, 1)), 1)
    ring = [[77.02, 31.92], [77.08, 31.92], [77.08, 31.98], [77.02, 31.98], [77.02, 31.92]]
    b = tmp_path / "b.geojson"
    b.write_text(json.dumps({"type": "Feature", "geometry": {"type": "Polygon", "coordinates": [ring]}}))
    qa = terrain_qa.run([tile], b, tmp_path / "out", "EPSG:4326")
    assert qa["nodata_percent_inside"] == 0 and 30 < qa["boundary_area_km2"] < 45
    assert scan([tmp_path]).query("format == '.tif'").usable.all()
