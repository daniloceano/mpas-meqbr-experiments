#!/usr/bin/env python
"""MEQ-07.2 — one read-only pass over the EXP03 production for maps and P1 tests.

For each month of 2021-11 .. 2023-06 it reads the horizontal wind of every
hourly ``history`` file and writes, in a NEW directory:

* ``maps_YYYY-MM.npz``   per-cell sums by UTC hour at 10 and 100 m (speed,
  speed**3, u, v), monthly sums at 50, 150 and 200 m (speed, speed**3), and the
  100 m and 150 m speed histograms (0.5 m/s bins);
* ``cells_YYYY-MM.npz``  hourly profiles below 300 m and surface variables of the
  cells around the validation sites.

Heights are above ground: u and v are interpolated linearly in height with
per-cell weights (over sea the layer centres already fall on the targets).
One process. Stops with exit code 3 if the production slows by more than 5 %.

    python accumulate_domain_wind.py --repo <repo> --run <prod/run> --out <new dir> [--limit 48]
"""
from __future__ import annotations

import argparse, json, sys, time
from pathlib import Path

import numpy as np
import pandas as pd
from netCDF4 import Dataset

START, END = "2021-11-01 00:00", "2023-06-30 23:00"
FMT = "history.%Y-%m-%d_%H.%M.%S.nc"
TARGETS = (50, 100, 150, 200)
NLEV = 7
BINS = 80                         # 0.5 m/s, last bin is >= 39.5 m/s
SURF = ("u10", "v10", "t2m", "hpbl", "hfx", "lh", "ust", "znt", "sst", "skintemp", "zol")
POINTS = {"P0": (-2.694107, -42.554807, 20), "P1": (-2.724877, -42.575182, 20),
          "LPI": (-4.8789425, -37.1478801, 12), "ANM": (-4.70467, -36.82571, 4)}


def rate(run: Path, hours: float) -> int:
    t = time.time() - hours * 3600
    return sum(1 for f in run.glob("history.*.nc") if f.stat().st_mtime > t)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    for n in ("repo", "run", "out"):
        ap.add_argument(f"--{n}", type=Path, required=True)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--base-hours", type=int, default=24, help="window before the start that sets the reference production rate; 3 h is too noisy")
    a = ap.parse_args()
    sys.path.insert(0, str(a.repo / "src"))
    from mpas_meqbr import vertical
    from mpas_meqbr.config import load_config
    a.out.mkdir(parents=True, exist_ok=True)
    times = pd.date_range(START, END, freq="h")
    files = [a.run / t.strftime(FMT) for t in times]
    lost = [f.name for f in files if not f.exists()]
    if lost:
        raise SystemExit(f"{len(lost)} files missing, first {lost[0]}")

    with Dataset(files[0]) as d:
        d.set_auto_mask(False)
        lat = np.degrees(d["latCell"][:]); lon = (np.degrees(d["lonCell"][:]) + 180) % 360 - 180
        mask, zg = d["landmask"][:], d["zgrid"][:]
    h = vertical.heights_above_ground(zg)[:, :NLEV].astype("f4")
    nc = len(lat); rows = np.arange(nc)
    w = {}
    for z in TARGETS:
        k = np.clip((h < z).sum(1), 1, NLEV - 1)
        f = ((z - h[rows, k - 1]) / (h[rows, k] - h[rows, k - 1])).astype("f4")
        assert ((f >= 0) & (f <= 1)).all(), f"{z} m outside the levels read"
        w[z] = (k, f)
    pts = dict(POINTS)
    for st in load_config().surface["stations"]:
        pts[st["id"]] = (st["lat"], st["lon"], 4)
    sel = set()
    for la, lo, n in pts.values():
        sel |= set(np.argsort(np.hypot(lat - la, (lon - lo) * np.cos(np.radians(la))))[:n].tolist())
    sel = np.array(sorted(sel))
    if not (a.out / "mesh.npz").exists():
        np.savez_compressed(a.out / "mesh.npz", lat=lat, lon=lon, landmask=mask, height=h[sel], cells=sel, terrain=zg[:, 0])

    base = rate(a.run, a.base_hours) * 3 / a.base_hours
    print(f"{len(files)} files, {nc} cells, {len(sel)} point cells; production {base:.1f} files/3 h over {a.base_hours} h", flush=True)
    if a.limit:
        files, times = files[:a.limit], times[:a.limit]
    months, t0, done = times.strftime("%Y-%m"), time.time(), 0
    for m in pd.unique(months):
        final = a.out / (f"maps_{m}.npz" if not a.limit else f"test_maps_{m}.npz")
        if final.exists() and not a.limit:
            continue
        ii = np.flatnonzero(months == m)
        H = {f"{v}_{z}": np.zeros((24, nc), "f4") for z in (10, 100) for v in ("s", "s3", "u", "v")}
        M = {f"{v}_{z}": np.zeros(nc, "f8") for z in (50, 150, 200) for v in ("s", "s3")}
        hist = {z: np.zeros(nc * BINS, "u2") for z in (100, 150)}
        n = np.zeros(24, int)
        P = {k: np.zeros((len(ii), len(sel), NLEV), "f4") for k in ("u", "v", "theta")}
        P |= {k: np.zeros((len(ii), len(sel)), "f4") for k in SURF}
        for j, i in enumerate(ii):
            hr = times[i].hour
            with Dataset(files[i]) as d:
                d.set_auto_mask(False)
                stamp = b"".join(d["xtime"][0]).decode().strip("\x00 ").replace("_", " ")
                if pd.Timestamp(stamp) != times[i]:
                    raise SystemExit(f"{files[i].name}: xtime {stamp}")
                U, V = d["uReconstructZonal"][0][:, :NLEV], d["uReconstructMeridional"][0][:, :NLEV]
                surf = {k: d[k][0] for k in SURF if k in ("u10", "v10")}
                for k in SURF:
                    P[k][j] = (surf[k] if k in surf else d[k][0])[sel]
                P["theta"][j] = d["theta"][0][sel][:, :NLEV]
            P["u"][j], P["v"][j] = U[sel], V[sel]
            n[hr] += 1
            lev = {10: (surf["u10"], surf["v10"])}
            for z, (k, f) in w.items():
                lev[z] = (U[rows, k - 1] * (1 - f) + U[rows, k] * f, V[rows, k - 1] * (1 - f) + V[rows, k] * f)
            for z, (u, v) in lev.items():
                s = np.hypot(u, v)
                if not np.isfinite(s).all() or s.max() > 80:
                    raise SystemExit(f"{files[i].name}: invalid wind at {z} m")
                if z in (10, 100):
                    H[f"s_{z}"][hr] += s; H[f"s3_{z}"][hr] += s ** 3; H[f"u_{z}"][hr] += u; H[f"v_{z}"][hr] += v
                else:
                    M[f"s_{z}"] += s; M[f"s3_{z}"] += s ** 3
                if z in hist:
                    hist[z][rows * BINS + np.minimum((s * 2).astype(int), BINS - 1)] += 1
            done += 1
            if a.limit is None and done % 240 == 0:
                now = rate(a.run, 3)
                print(f"{times[i]} {done}/{len(files)} {time.time() - t0:.0f}s production {now}/3h", flush=True)
                if now < 0.95 * base:
                    time.sleep(600)              # a restart write can hold files back: look twice
                    if rate(a.run, 3) < 0.95 * base:
                        print("STOP: production slower", flush=True); return 3
        pre = "test_" if a.limit else ""
        np.savez_compressed(a.out / f"{pre}cells_{m}.npz", time=times[ii].values.astype("M8[s]").astype("i8"), **P)
        tmp = a.out / f"{pre}tmp_{m}.npz"
        np.savez(tmp, n=n, **H, **M, **{f"hist_{z}": x.reshape(nc, BINS) for z, x in hist.items()})
        tmp.rename(final)
    el = time.time() - t0
    print(f"done {done} files in {el:.0f} s ({el / max(done, 1):.3f} s/file); production {rate(a.run, 3)}/3 h", flush=True)
    (a.out / "summary.json").write_text(json.dumps(dict(files=done, seconds=round(el), baseline_3h=base, end_3h=rate(a.run, 3)))) 
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
