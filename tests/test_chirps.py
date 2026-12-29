"""Software-mechanics tests on synthetic rasters; not rainfall observations."""
import numpy as np, pandas as pd, rasterio
from rasterio.transform import from_origin
from experiments.src.extract_chirps import cog_path, extract, features


def _make(base, day, value):
    path = __import__("pathlib").Path(cog_path(str(base), day))
    path.parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(path, "w", driver="GTiff", height=4, width=4, count=1, dtype="float32",
                       crs="EPSG:4326", transform=from_origin(77.0, 32.2, 0.05, 0.05), nodata=-9999) as d:
        d.write(np.full((4, 4), value, dtype="float32"), 1)


def _events():
    return pd.DataFrame({"event_id": ["a"], "date": [pd.Timestamp("2001-02-05")],
                         "latitude": [32.1], "longitude": [77.1]})


def test_complete_windows(tmp_path):
    for lag in range(31):
        _make(tmp_path, pd.Timestamp("2001-02-05") - pd.Timedelta(days=lag), 2.0)
    s, errors = extract(_events(), str(tmp_path), retries=1)
    f = features(s).iloc[0]
    assert not errors and len(s) == 31 and (s.status == "ok").all()
    assert f.rain_event_day_mm == 2 and f.antecedent_7d_mm == 14 and f.antecedent_30d_mm == 60


def test_missing_and_nodata_never_become_zero(tmp_path):
    for lag in range(31):
        if lag != 10:  # one file absent
            _make(tmp_path, pd.Timestamp("2001-02-05") - pd.Timedelta(days=lag), -9999 if lag == 5 else 1.0)
    s, errors = extract(_events(), str(tmp_path), retries=1)
    f = features(s).iloc[0]
    assert set(s.status) == {"ok", "nodata", "read_failed"} and len(errors) == 1
    assert f.antecedent_3d_mm == 3 and np.isnan(f.antecedent_7d_mm) and np.isnan(f.antecedent_30d_mm)
    assert f.antecedent_30d_valid_days == 28
