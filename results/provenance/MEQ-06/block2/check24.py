#!/usr/bin/env python
"""MEQ-06.10 — check of the first 24 simulated hours of block 2 (called by the driver; read-only on run/).

1. Non-finite values in every float variable of history 2023-07-01_01 .. 2023-07-02_00, and implausible wind.
2. Continuity of the 10 m and 100 m wind across the block boundary: RMS and maximum of the hour-to-hour vector
   change, 2023-06-30 12 -> 2023-07-01 12, and point values at P0, LPI and ANM. The change across 23 -> 00 -> 01
   is compared with the same hours of the previous seven days.
Exit: 0 = valid; 1 = could not run; 2 = invalid values (driver stops). Continuity is reported, never stops the run.
    python check24.py <run_dir> <out_txt>
"""
import sys
from datetime import datetime, timedelta
from pathlib import Path
import numpy as np
from netCDF4 import Dataset

RUN, OUT = Path(sys.argv[1]), Path(sys.argv[2]); T0 = datetime(2023, 7, 1)
fn = lambda t: RUN / f"history.{t:%Y-%m-%d_%H}.00.00.nc"
with Dataset(fn(T0)) as d:
    lat, lon = np.degrees(d["latCell"][:]), np.degrees(d["lonCell"][:]); lon = np.where(lon > 180, lon - 360, lon)
    zg = np.asarray(d["zgrid"][:], np.float64); land = np.asarray(d["landmask"][:]).reshape(-1)[:lat.size]
zc = 0.5 * (zg[:, :-1] + zg[:, 1:]) - zg[:, :1]; k = np.clip((zc < 100).sum(1) - 1, 0, zc.shape[1] - 2)
i = np.arange(zc.shape[0]); w = (100 - zc[i, k]) / (zc[i, k + 1] - zc[i, k])
cells = {s: int(np.argmin(np.where(land == 0, (lat - a) ** 2 + ((lon - o) * np.cos(np.radians(a))) ** 2, np.inf)))
         for s, (a, o) in {"P0": (-2.694107, -42.554807), "LPI": (-4.8789425, -37.1478801), "ANM": (-4.70467, -36.82571)}.items()}


def wind(t):
    with Dataset(fn(t)) as d:
        d.set_auto_mask(False)
        U, V = d["uReconstructZonal"][0].astype(np.float64), d["uReconstructMeridional"][0].astype(np.float64)
        return {"10m": (d["u10"][0].astype(np.float64), d["v10"][0].astype(np.float64)),
                "100m": tuple(X[i, k] * (1 - w) + X[i, k + 1] * w for X in (U, V))}


out, bad, nv, vmax = [], [], 0, 0.0
for h in range(1, 25):
    t = T0 + timedelta(hours=h)
    with Dataset(fn(t)) as d:
        d.set_auto_mask(False)
        for v in d.variables:
            x = d[v][:]
            if x.dtype.kind == "f":
                nv += 1
                if not np.isfinite(x).all(): bad.append(f"{t:%Y-%m-%d_%H} {v}: {int((~np.isfinite(x)).sum())} non-finite")
        vmax = max(vmax, float(np.hypot(d["u10"][0], d["v10"][0]).max()))
if vmax > 75: bad.append(f"10 m wind {vmax:.1f} m/s")
out.append(f"invalid values, 2023-07-01_01 .. 2023-07-02_00: {len(bad)} in {nv} field-hours; max 10 m wind {vmax:.1f} m/s")
out += ["  " + b for b in bad[:20]]


def step(t, lev, a, b):
    d = np.hypot(b[lev][0] - a[lev][0], b[lev][1] - a[lev][1]); return np.sqrt((d ** 2).mean()), d.max()


W = {h: wind(T0 + timedelta(hours=h)) for h in range(-12, 13)}
out.append("hour-to-hour vector change (m/s)\ttransition\trms10\tmax10\trms100\tmax100")
for h in range(-11, 13):
    r = [x for lev in ("10m", "100m") for x in step(h, lev, W[h - 1], W[h])]
    out.append(f"\t{T0 + timedelta(hours=h - 1):%m-%d %H} -> {T0 + timedelta(hours=h):%H}\t" + "\t".join(f"{x:.3f}" for x in r) + ("  <- boundary" if h in (0, 1) else ""))
prev = {h: [] for h in (0, 1)}
for dd in range(1, 8):
    f = {h: wind(T0 - timedelta(days=dd) + timedelta(hours=h)) for h in (-1, 0, 1)}
    for h in (0, 1): prev[h].append([step(h, lev, f[h - 1], f[h])[0] for lev in ("10m", "100m")])
ratio = []
for h, lab in ((0, "23->00"), (1, "00->01")):
    for j, lev in enumerate(("10m", "100m")):
        p = np.array(prev[h])[:, j]; c = step(h, lev, W[h - 1], W[h])[0]; ratio.append(c / p.max())
        out.append(f"{lab} {lev}: rms {c:.3f}; same hours of the previous 7 days: {p.min():.3f}-{p.max():.3f}")
out.append("speed (m/s)\ttime\t" + "\t".join(f"{s}_{l}" for s in cells for l in ("10m", "100m")))
for h in range(-3, 5):
    out.append(f"\t{T0 + timedelta(hours=h):%m-%d %H}\t" + "\t".join(f"{np.hypot(W[h][l][0][c], W[h][l][1][c]):.2f}" for c in cells.values() for l in ("10m", "100m")))
out.append(f"RESULT invalid={len(bad)} continuity={'ok' if max(ratio) <= 1.25 else 'REVIEW'} (boundary rms / max of previous 7 days = {max(ratio):.2f})")
OUT.write_text("\n".join(out) + "\n"); print("\n".join(out)); sys.exit(2 if bad else 0)
