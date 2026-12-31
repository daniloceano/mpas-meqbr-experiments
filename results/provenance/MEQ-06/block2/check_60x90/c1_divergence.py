#!/usr/bin/env python
"""MEQ-06.10 C1 — growth of the 60 x 90 rank difference from 2021-10-21 00 to 2021-11-01 00.

Reference: validated EXP03 leg (60 ranks); production: 90 ranks. Same 10 m / 100 m wind
definition and cells as compare_60x90.py. RMS = rms of the speed difference; vector RMS also
given. First hours are also compared for all history variables. Read-only.
    python c1_divergence.py <ref_dir> <prod_dir> <out_dir>
"""
import sys
from datetime import datetime, timedelta
from multiprocessing import get_context
from pathlib import Path
import numpy as np
from netCDF4 import Dataset

REF, PRD, OUT = map(Path, sys.argv[1:4]); OUT.mkdir(parents=True, exist_ok=True)
T0 = datetime(2021, 10, 21); name = lambda h: f"history.{T0 + timedelta(hours=h):%Y-%m-%d_%H}.00.00.nc"
SITES = {"P0": (-2.694107, -42.554807), "LPI": (-4.8789425, -37.1478801), "ANM": (-4.70467, -36.82571)}
with Dataset(PRD / name(0)) as d:
    lat, lon = np.degrees(d["latCell"][:]), np.degrees(d["lonCell"][:]); lon = np.where(lon > 180, lon - 360, lon)
    zg = np.asarray(d["zgrid"][:], np.float64); land = np.asarray(d["landmask"][:]).reshape(-1)[:lat.size]
zc = 0.5 * (zg[:, :-1] + zg[:, 1:]) - zg[:, :1]; k = np.clip((zc < 100).sum(1) - 1, 0, zc.shape[1] - 2)
i = np.arange(zc.shape[0]); w = (100 - zc[i, k]) / (zc[i, k + 1] - zc[i, k])
cells = {s: int(np.argmin(np.where(land == 0, (lat - a) ** 2 + ((lon - o) * np.cos(np.radians(a))) ** 2, np.inf))) for s, (a, o) in SITES.items()}


def fields(f):
    with Dataset(f) as d:
        u10, v10 = (np.asarray(d[v][0], np.float64) for v in ("u10", "v10"))
        U, V = (np.asarray(d[v][0], np.float64) for v in ("uReconstructZonal", "uReconstructMeridional"))
    return {"10m": (u10, v10), "100m": tuple(X[i, k] * (1 - w) + X[i, k + 1] * w for X in (U, V))}


def hour(h):
    if not ((REF / name(h)).exists() and (PRD / name(h)).exists()):
        return h, None, None
    a, b = fields(REF / name(h)), fields(PRD / name(h)); r = {}
    for lev in a:
        (ua, va), (ub, vb) = a[lev], b[lev]; d = np.hypot(ub, vb) - np.hypot(ua, va)
        r[lev] = (np.sqrt((d ** 2).mean()), np.abs(d).max(), np.sqrt(((ub - ua) ** 2 + (vb - va) ** 2).mean()), int((d != 0).sum()), *[d[c] for c in cells.values()])
    diff = None
    if h <= 6:
        diff = []
        with Dataset(REF / name(h)) as x, Dataset(PRD / name(h)) as y:
            for v in x.variables:
                p, q = np.asarray(x[v][:]), np.asarray(y[v][:])
                if p.tobytes() != q.tobytes():
                    diff.append(f"{v}:{np.nanmax(np.abs(p.astype(float) - q.astype(float))):.3g}" if p.dtype.kind in "fi" else v)
    return h, r, diff


with get_context("fork").Pool(11) as pool:
    res = pool.map(hour, range(265), chunksize=4)
miss = [name(h) for h, r, _ in res if r is None]; ok = {h: r for h, r, _ in res if r}
hdr = "hour\ttime\tlevel\trms_speed\tmax_speed\trms_vector\tn_cells_differ\t" + "\t".join(f"d_{s}" for s in cells)
rows = [f"{h}\t{T0 + timedelta(hours=h):%Y-%m-%d_%H}\t{l}\t" + "\t".join(f"{x:.4g}" for x in v) for h, r in ok.items() for l, v in r.items()]
(OUT / "c1_divergence_hourly.tsv").write_text(hdr + "\n" + "\n".join(rows) + "\n")
out = [f"60 x 90 divergence since 2021-10-21 00; cells={i.size}; missing files: {miss or 'none'}", "cells: " + str(cells)]
for h, _, d in res[:7]:
    out.append(f"h{h}: variables that differ ({len(d) if d is not None else '-'}): {' '.join(d or []) or 'none'}")
out.append("hour\trms10\tmax10\trms100\tmax100\tcells_differ_100")
for h in [0, 1, 2, 3, 4, 5, 6, 9, 12, 18, 24, 36, 48]:
    if h in ok: r = ok[h]; out.append(f"{h}\t{r['10m'][0]:.4g}\t{r['10m'][1]:.4g}\t{r['100m'][0]:.4g}\t{r['100m'][1]:.4g}\t{r['100m'][3]}")
out.append("day (24 h window)\trms10\tmax10\trms100\tmax100")
for dd in range(11):
    q = [ok[h] for h in range(24 * dd + 1, 24 * dd + 25) if h in ok]
    f = lambda l: (np.sqrt(np.mean([x[l][0] ** 2 for x in q])), max(x[l][1] for x in q))
    out.append(f"{T0 + timedelta(days=dd):%Y-%m-%d}\t" + "\t".join(f"{x:.4g}" for l in ("10m", "100m") for x in f(l)))
(OUT / "c1_divergence_summary.txt").write_text("\n".join(out) + "\n"); print("\n".join(out))
