"""Sample CHIRPS v3 daily RNL rainfall at event points (event day + 30 preceding days).

Input CSV columns: event_id, date (YYYY-MM-DD), latitude, longitude (WGS84).
Missing values stay missing: a window total is produced only if every day in it is valid.
Daily COGs are read remotely (HTTP range requests); nothing is downloaded in full.
"""
from __future__ import annotations
import argparse, hashlib, json, logging, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd
import rasterio
from rasterio.windows import Window

BASE_URL = "https://data.source.coop/wfp/chirps-rnl-daily"
NODATA = -9999.0
MAX_LAG = 30
WINDOWS = (3, 7, 15, 30)  # antecedent days, excluding the event day
log = logging.getLogger("chirps")


def cog_path(base: str, day: pd.Timestamp) -> str:
    return f"{base.rstrip('/')}/v3.0/{day:%Y/%m/%d}/chirps-v3.0.rnl.{day:%Y.%m.%d}.tif"


def load_events(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, dtype={"event_id": str})
    missing = {"event_id", "date", "latitude", "longitude"} - set(df.columns)
    if missing:
        raise ValueError(f"Events file is missing columns: {sorted(missing)}")
    df["date"] = pd.to_datetime(df["date"], format="%Y-%m-%d", errors="raise")
    if df[["event_id", "date", "latitude", "longitude"]].isna().any().any():
        raise ValueError("Events file has empty event_id, date or coordinates.")
    if df.event_id.duplicated().any():
        raise ValueError("event_id must be unique.")
    if not (df.latitude.between(-90, 90).all() and df.longitude.between(-180, 180).all()):
        raise ValueError("Coordinates out of range.")
    return df


def sample_day(path: str, points: pd.DataFrame) -> list[tuple]:
    """Return (value, status, row, col) for each point."""
    out = []
    with rasterio.open(path) as src:
        if src.crs is None or not src.crs.is_geographic:
            raise ValueError(f"Expected a geographic CRS: {path}")
        for p in points.itertuples():
            row, col = src.index(p.longitude, p.latitude)
            if not (0 <= row < src.height and 0 <= col < src.width):
                out.append((np.nan, "outside_raster", row, col))
                continue
            v = float(src.read(1, window=Window(col, row, 1, 1))[0, 0])
            if not np.isfinite(v) or v == NODATA or v < 0:
                out.append((np.nan, "nodata", row, col))
            else:
                out.append((v, "ok", row, col))
    return out


def extract(events: pd.DataFrame, base: str, retries: int = 4, backoff: float = 2.0,
            workers: int = 1):
    req = pd.DataFrame(
        [(e.event_id, e.date, lag, e.date - pd.Timedelta(days=lag), e.latitude, e.longitude)
         for e in events.itertuples() for lag in range(MAX_LAG + 1)],
        columns=["event_id", "event_date", "lag_days", "date", "latitude", "longitude"])
    rows, errors = [], {}
    groups = req.groupby("date")
    def read(item):
        day, pts = item
        path = cog_path(base, day)
        error = None
        for attempt in range(1, retries + 1):
            try:
                with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_TIMEOUT="60"):
                    return day, pts, sample_day(path, pts), None
            except rasterio.errors.RasterioIOError as exc:
                error = str(exc)
                log.warning("%s attempt %d/%d failed: %s", f"{day:%F}", attempt, retries, exc)
                if attempt < retries:
                    time.sleep(backoff ** attempt)
        return day, pts, [(np.nan, "read_failed", -1, -1)] * len(pts), error

    with ThreadPoolExecutor(max_workers=workers) as pool:
        for i, (day, pts, result, error) in enumerate(pool.map(read, groups), 1):
            if error:
                errors[f"{day:%Y-%m-%d}"] = error
            for p, (v, status, r, c) in zip(pts.itertuples(), result):
                rows.append((p.event_id, p.event_date, p.date, p.lag_days, v, status, r, c))
            if i % 100 == 0 or i == len(groups):
                log.info("%d/%d dates processed", i, len(groups))
    samples = pd.DataFrame(rows, columns=["event_id", "event_date", "date", "lag_days",
                                          "rain_mm", "status", "cell_row", "cell_col"])
    return samples.sort_values(["event_id", "lag_days"]).reset_index(drop=True), errors


def features(samples: pd.DataFrame) -> pd.DataFrame:
    out = []
    for eid, g in samples.groupby("event_id"):
        s = g.set_index("lag_days").rain_mm
        rec = {"event_id": eid, "rain_event_day_mm": s.get(0, np.nan)}
        for n in WINDOWS:
            w = s.reindex(range(1, n + 1))
            rec[f"antecedent_{n}d_mm"] = w.sum() if w.notna().all() else np.nan
            rec[f"antecedent_{n}d_valid_days"] = int(w.notna().sum())
        out.append(rec)
    return pd.DataFrame(out)


def check_manifest(samples: pd.DataFrame, path: Path) -> dict:
    m = pd.read_csv(path, dtype={"event_id": str})
    if not {"event_id", "date"} <= set(m.columns):
        raise ValueError(f"Manifest needs event_id and date columns; found {list(m.columns)}")
    want = set(zip(m.event_id, pd.to_datetime(m.date).dt.strftime("%Y-%m-%d")))
    got = set(zip(samples.event_id, samples.date.dt.strftime("%Y-%m-%d")))
    return {"manifest_records": len(m), "requested": len(got), "only_in_manifest": len(want - got),
            "only_requested": len(got - want), "match": want == got}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--events", type=Path, required=True)
    p.add_argument("--out-dir", type=Path, default=Path("data/processed/chirps_v3"))
    p.add_argument("--base", default=BASE_URL, help="Archive URL or local mirror")
    p.add_argument("--retries", type=int, default=4)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--manifest", type=Path, help="CSV with event_id and date columns to verify requests against")
    p.add_argument("--overwrite", action="store_true")
    a = p.parse_args()
    if a.retries < 1:
        p.error("--retries must be at least 1")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    samples_csv = a.out_dir / "HydraXAI_CHIRPS_event_daily_samples.csv"
    if samples_csv.exists() and not a.overwrite:
        p.error(f"{samples_csv} exists; use --overwrite or another --out-dir")
    events = load_events(a.events)
    samples, errors = extract(events, a.base, a.retries, workers=a.workers)
    a.out_dir.mkdir(parents=True, exist_ok=True)
    samples.to_csv(samples_csv, index=False)
    features(samples).to_csv(a.out_dir / "HydraXAI_CHIRPS_event_rainfall_features.csv", index=False)
    samples[samples.status != "ok"][["event_id", "date", "lag_days", "status"]].to_csv(
        a.out_dir / "missing_dates.csv", index=False)
    manifest_check = check_manifest(samples, a.manifest) if a.manifest else None
    complete = bool((samples.status == "ok").all()) and (manifest_check is None or manifest_check["match"])
    qa = {
        "run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": a.base, "product": "CHIRPS v3 daily RNL", "doi": "10.15780/G2JQ0P",
        "events_sha256": hashlib.sha256(a.events.read_bytes()).hexdigest(),
        "n_events": len(events), "n_samples": len(samples),
        "n_unique_dates": int(samples.date.nunique()),
        "status_counts": samples.status.value_counts().to_dict(),
        "n_distinct_cells": int(samples[samples.cell_row >= 0][["cell_row", "cell_col"]].drop_duplicates().shape[0]),
        "failed_dates": errors, "manifest_check": manifest_check, "complete": complete,
    }
    (a.out_dir / "QA_report.json").write_text(json.dumps(qa, indent=2), encoding="utf-8")
    log.info("complete=%s status=%s", complete, qa["status_counts"])
    raise SystemExit(0 if complete else 2)


if __name__ == "__main__":
    main()
