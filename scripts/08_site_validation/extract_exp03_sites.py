#!/usr/bin/env python
"""MEQ-07.1 — EXP03 production series at the validation sites (read only).

Reads ``history.*.nc`` of the MEQ-06 production from 2021-11-01 00 to
2023-06-30 23 UTC, only the site cells (NetCDF hyperslab, never a full field):
profilers and the ANM platform take the nearest *ocean* cell, ISD stations the
nearest *land* cell (MEQ-03 criteria). One process; run with nice/ionice/taskset.

    python extract_exp03_sites.py --repo <repo> --run <prod/run> --out <new dir>
        [--limit 24]            # timing test
The job stops (exit 3) if the production throughput, measured from history
mtimes, falls more than 5 % below its value before the job, or past 12 h.
Re-running resumes from the monthly parts already written.
"""
from __future__ import annotations

import argparse, hashlib, json, sys, time
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr
from netCDF4 import Dataset

VARS_3D = ["uReconstructZonal", "uReconstructMeridional"]
VARS_2D = ["u10", "v10", "t2m", "hpbl", "hfx", "lh", "sst"]
START, END = pd.Timestamp("2021-11-01 00:00"), pd.Timestamp("2023-06-30 23:00")
FMT = "history.%Y-%m-%d_%H.%M.%S.nc"
ANM = ("ANM", -4.70467, -36.82571)
P1 = ("P1", -2.724877, -42.575182)


def throughput(run: Path, hours: float, now: float) -> float:
    """Simulated days per wall day from history mtimes in the last *hours*."""
    n = sum(1 for f in run.glob("history.*.nc") if f.stat().st_mtime > now - hours * 3600)
    return n / 24.0 / (hours / 24.0)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", type=Path, required=True)
    ap.add_argument("--run", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    sys.path.insert(0, str(a.repo / "src"))
    from mpas_meqbr import io, mesh, vertical
    from mpas_meqbr.config import load_config
    cfg = load_config()
    a.out.mkdir(parents=True, exist_ok=True)

    times = pd.date_range(START, END, freq="h")
    files = [a.run / t.strftime(FMT) for t in times]
    missing = [f.name for f in files if not f.exists()]
    if missing:
        raise SystemExit(f"{len(missing)} history files missing, e.g. {missing[:3]}")

    static = io.read_static(files[0], ["latCell", "lonCell", "landmask"])
    lon, lat = io.cell_lonlat_degrees(static["latCell"], static["lonCell"])
    ocean = static["landmask"]

    def nearest(slat, slon, land):
        mask = 1 - ocean if land else ocean
        return mesh.nearest_cells(lat, lon, slat, slon, landmask=mask, ocean_only=True, k=1)[0]

    sites = [(k, cfg.site(k).lat, cfg.site(k).lon, False) for k in ("P0", "LPI")]
    sites += [(*ANM, False)]
    seen = set()
    for st in cfg.surface["stations"]:
        if st["id"] not in seen:
            seen.add(st["id"])
            sites.append((st["id"], st["lat"], st["lon"], True))
    meta = []
    for key, slat, slon, land in sites:
        m = nearest(slat, slon, land)
        meta.append(dict(site=key, site_lat=slat, site_lon=slon, cell=m.index, cell_lat=m.lat,
                         cell_lon=m.lon, distance_km=round(m.distance_km, 3),
                         surface="land" if land else "ocean"))
    p1 = nearest(P1[1], P1[2], False)
    p0_cell = meta[0]["cell"]
    print(f"P0 cell {p0_cell}; P1 cell {p1.index} ({p1.distance_km:.2f} km); same={p1.index == p0_cell}")
    if p1.index != p0_cell:
        meta.append(dict(site="P1", site_lat=P1[1], site_lon=P1[2], cell=p1.index, cell_lat=p1.lat,
                         cell_lon=p1.lon, distance_km=round(p1.distance_km, 3), surface="ocean"))
    cells = [m["cell"] for m in meta]

    with Dataset(files[0]) as ds:
        zg = np.stack([ds.variables["zgrid"][c, :] for c in cells])
    h = np.stack([vertical.heights_above_ground(z) for z in zg])
    nk = int(max(np.searchsorted(row, 251.0) for row in h))
    h = h[:, :nk]
    print(f"{len(cells)} cells, {nk} levels up to {h.max():.1f} m AGL")
    pd.DataFrame(meta).to_csv(a.out / "site_cells.csv", index=False)

    now0 = time.time()
    base = throughput(a.run, 6, now0)
    print(f"production baseline (6 h): {base:.2f} sim days/day", flush=True)

    def read(path):
        row = {v: np.empty((len(cells), nk), np.float32) for v in VARS_3D}
        row |= {v: np.empty(len(cells), np.float32) for v in VARS_2D}
        with Dataset(path) as ds:
            ds.set_auto_mask(False)
            stamp = b"".join(ds.variables["xtime"][0]).decode().strip("\x00 ")
            for v in VARS_3D:
                for j, c in enumerate(cells):
                    row[v][j] = ds.variables[v][0, c, 0:nk]
            for v in VARS_2D:
                for j, c in enumerate(cells):
                    row[v][j] = ds.variables[v][0, c]
        return row, stamp

    def write(part, tms, rows, listing):
        ds = xr.Dataset(
            {v: (("time", "site", "level"), np.stack([r[v] for r in rows])) for v in VARS_3D}
            | {v: (("time", "site"), np.stack([r[v] for r in rows])) for v in VARS_2D},
            coords={"time": tms, "site": [m["site"] for m in meta]})
        ds["height_agl"] = (("site", "level"), h.astype(np.float32))
        tmp = part.with_suffix(".tmp")
        ds.to_netcdf(tmp)
        tmp.replace(part)
        pd.DataFrame(listing).to_csv(part.with_suffix(".files.csv"), index=False)

    if a.limit:
        files, times = files[:a.limit], times[:a.limit]
    months = times.to_period("M")
    done, t0 = 0, time.time()
    for month in months.unique():
        idx = np.flatnonzero(months == month)
        part = a.out / (f"test_{a.limit}.nc" if a.limit else f"part_{month}.nc")
        if part.exists() and not a.limit:
            continue
        rows, listing = [], []
        for i in idx:
            st = files[i].stat()
            row, stamp = read(files[i])
            if pd.Timestamp(stamp.replace("_", " ")) != times[i]:
                raise SystemExit(f"{files[i].name}: xtime {stamp} differs from file name")
            rows.append(row)
            listing.append(dict(file=files[i].name, size=st.st_size, mtime=int(st.st_mtime)))
            done += 1
        write(part, times[idx], rows, listing)
        now = time.time()
        el = now - t0
        msg = f"{month}: {len(idx)} files, {done} done, {done / el:.2f} files/s, elapsed {el/3600:.2f} h"
        if el > 3600:
            rate = throughput(a.run, min(el / 3600, 3), now)
            msg += f", production {rate:.2f} sim d/d ({100 * (rate / base - 1):+.1f} %)"
            if rate < 0.95 * base:
                print(msg + "\nSTOP: production throughput fell more than 5 %")
                return 3
        print(msg, flush=True)
        if el > 12 * 3600:
            print("STOP: past 12 h")
            return 3
    el = time.time() - t0
    now = time.time()
    summary = dict(files_read=done, seconds=round(el, 1), start_utc=time.strftime("%FT%TZ", time.gmtime(now0)),
                   end_utc=time.strftime("%FT%TZ", time.gmtime(now)), baseline_6h=base,
                   production_during=throughput(a.run, max(el / 3600, 1.0), now))
    (a.out / ("summary_test.json" if a.limit else f"summary_{int(now)}.json")).write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
