"""Run the stages whose inputs exist; report the rest as skipped."""
from __future__ import annotations
import argparse, json, logging, subprocess, sys
from pathlib import Path
import yaml


def stages(c: dict) -> list[tuple[str, list, list]]:
    out = Path(c["output_dir"])
    samples = out / "chirps_v3" / "HydraXAI_CHIRPS_event_daily_samples.csv"
    chirps = ["experiments/src/extract_chirps.py", "--events", c["events"], "--out-dir", out / "chirps_v3",
              "--overwrite"] + (["--manifest", c["manifest"]] if c.get("manifest") else [])
    return [
        ("terrain", ["experiments/src/terrain_qa.py", "--tiles", *c["dem_tiles"], "--boundary", c["boundary"],
                     "--boundary-crs", c["boundary_crs"], "--out-dir", out / "terrain_qa"],
         [*c["dem_tiles"], c["boundary"]]),
        ("rainfall", chirps, [c["events"]] + ([c["manifest"]] if c.get("manifest") else [])),
        ("anomaly", ["experiments/src/rainfall_anomaly.py", "--events", c["events"], "--event-samples", samples,
                     "--out-dir", out / "anomaly"], [c["events"], samples]),
    ]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config", type=Path, default=Path("configs/research.yaml"))
    a = p.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    config = yaml.safe_load(a.config.read_text(encoding="utf-8"))
    status = {}
    for name, cmd, inputs in stages(config):
        missing = [str(i) for i in inputs if not Path(i).exists()]
        if missing:
            status[name] = {"status": "skipped", "missing": missing}
            continue
        code = subprocess.run([sys.executable, *map(str, cmd)]).returncode
        status[name] = {"status": "ok" if code == 0 else "failed", "exit_code": code}
    print(json.dumps(status, indent=2))
    sys.exit(0 if all(s["status"] == "ok" for s in status.values()) else 2)


if __name__ == "__main__":
    main()
