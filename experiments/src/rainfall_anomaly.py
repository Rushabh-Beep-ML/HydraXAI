"""Rank event rainfall against the same location and season in other years.

A percentile describes how unusual rainfall was. It is NOT a flood probability.
Reference windows end on the event's month-day +/- half_window days in each reference year
(event year excluded). A year counts only if all its windows are complete.
"""
from __future__ import annotations
import argparse, json, logging
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
try:
    from experiments.src import extract_chirps as ec
except ImportError:
    import extract_chirps as ec

LENGTHS = {"event_day": (0, 1), "antecedent_3d": (1, 3), "antecedent_7d": (1, 7),
           "antecedent_15d": (1, 15), "antecedent_30d": (1, 30)}  # (first lag, last lag)


def totals(series: pd.Series, anchor: pd.Timestamp) -> dict:
    out = {}
    for name, (a, b) in LENGTHS.items():
        w = series.reindex([anchor - pd.Timedelta(days=k) for k in range(a, b + 1)])
        out[name] = float(w.sum()) if w.notna().all() else np.nan
    return out


def anchors(date: pd.Timestamp, years, half_window: int):
    for y in years:
        if y == date.year:
            continue
        centre = date + pd.DateOffset(years=y - date.year)
        for k in range(-half_window, half_window + 1):
            yield y, centre + pd.Timedelta(days=k)


def reference_requests(events: pd.DataFrame, years, half_window: int) -> pd.DataFrame:
    """One pseudo-event per 31-day block needed to cover every reference window."""
    rows = []
    for e in events.itertuples():
        for y in years:
            if y == e.date.year:
                continue
            end = e.date + pd.DateOffset(years=y - e.date.year) + pd.Timedelta(days=half_window)
            first = end - pd.Timedelta(days=2 * half_window + 30)
            block = 0
            while end >= first:
                rows.append((f"{e.event_id}|{y}|{block}", end, e.latitude, e.longitude))
                end -= pd.Timedelta(days=31)
                block += 1
    return pd.DataFrame(rows, columns=["event_id", "date", "latitude", "longitude"])


def daily_series(samples: pd.DataFrame) -> dict:
    s = samples.assign(key=samples.event_id.str.split("|").str[0], date=pd.to_datetime(samples.date))
    return {k: g.drop_duplicates("date").set_index("date").rain_mm for k, g in s.groupby("key")}


def anomalies(events, event_samples, ref_samples, years, half_window=7, min_years=20):
    ev, ref = daily_series(event_samples), daily_series(ref_samples)
    rows, dist = [], []
    for e in events.itertuples():
        observed = totals(ev[e.event_id], e.date)
        table = pd.DataFrame([{"year": y, **totals(ref[e.event_id], d)} for y, d in anchors(e.date, years, half_window)])
        dist.append(table.assign(event_id=e.event_id))
        for name in LENGTHS:
            full = table.groupby("year")[name].apply(lambda s: s.notna().all())
            values = table[table.year.isin(full[full].index)][name].to_numpy()
            x, n = observed[name], int(full.sum())
            ok = np.isfinite(x) and n >= min_years
            rows.append({"event_id": e.event_id, "date": f"{e.date:%F}", "window": name, "observed_mm": x,
                         "reference_years": n,
                         "percentile": 100 * ((values < x).mean() + 0.5 * (values == x).mean()) if ok else np.nan,
                         "reference_median_mm": float(np.median(values)) if ok else np.nan,
                         "anomaly_mm": x - values.mean() if ok else np.nan})
    return pd.DataFrame(rows), pd.concat(dist, ignore_index=True)


def plots(result: pd.DataFrame, out: Path):
    fig, ax = plt.subplots(figsize=(8, 5))
    result.boxplot(column="percentile", by="window", ax=ax)
    ax.set_ylabel("Percentile against reference period"); ax.set_title(""); fig.suptitle("Event rainfall percentiles")
    fig.tight_layout(); fig.savefig(out / "percentile_distribution.png", dpi=200); plt.close(fig)
    piv = result.pivot(index="date", columns="window", values="percentile") if not result.duplicated(["date", "window"]).any() \
        else result.groupby(["date", "window"]).percentile.median().unstack()
    ax = piv.plot(marker="o", linestyle="", figsize=(10, 5))
    ax.set_ylabel("Percentile"); ax.set_xlabel("Event date (median where dates repeat)")
    ax.figure.tight_layout(); ax.figure.savefig(out / "event_timeline.png", dpi=200); plt.close(ax.figure)


def run(events_path: Path, event_samples: Path, out: Path, base: str, years=(1991, 2020),
        half_window: int = 7, workers: int = 4):
    events = ec.load_events(events_path)
    yrs = range(years[0], years[1] + 1)
    out.mkdir(parents=True, exist_ok=True)
    cache = out / "reference_daily_samples.csv"
    req = reference_requests(events, yrs, half_window)
    meta = {"reference_years": list(years), "half_window_days": half_window, "source": base,
            "events": events.assign(date=events.date.dt.strftime("%F")).to_dict("records")}
    meta_path = out / "reference_meta.json"
    if cache.exists() and meta_path.exists() and json.loads(meta_path.read_text()) == meta:
        ref = pd.read_csv(cache)
    else:
        ref, _ = ec.extract(req, base, workers=workers)
        ref.to_csv(cache, index=False)
        if not (ref.status == "read_failed").any():
            meta_path.write_text(json.dumps(meta))
    result, dist = anomalies(events, pd.read_csv(event_samples, dtype={"event_id": str}), ref, yrs, half_window)
    result.to_csv(out / "event_rainfall_anomalies.csv", index=False)
    dist.to_csv(out / "reference_distributions.csv", index=False)
    if result.percentile.notna().any():
        plots(result, out)
    (out / "QA_report.json").write_text(json.dumps({
        **{k: v for k, v in meta.items() if k != "events"}, "n_events": len(events),
        "reference_status": ref.status.value_counts().to_dict(),
        "percentiles_missing": int(result.percentile.isna().sum())}, indent=2))
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--events", type=Path, required=True)
    p.add_argument("--event-samples", type=Path, required=True)
    p.add_argument("--out-dir", type=Path, default=Path("data/processed/anomaly"))
    p.add_argument("--base", default=ec.BASE_URL)
    p.add_argument("--workers", type=int, default=4)
    a = p.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    result = run(a.events, a.event_samples, a.out_dir, a.base, workers=a.workers)
    raise SystemExit(2 if result.percentile.isna().any() else 0)


if __name__ == "__main__":
    main()
