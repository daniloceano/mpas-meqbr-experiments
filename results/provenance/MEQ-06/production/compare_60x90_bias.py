#!/usr/bin/env python
"""MEQ-06.9 — bias and time evolution of the MEQ-06.7 60 x 90 test (same cells and interpolation): EXP03 Nov/2021 at 60 ranks (validated leg) vs production at 90 ranks.

Hourly history 2021-11-01_01 .. 2021-12-01_00 (720 h; 11-01_00 is the restart instant of the
production and is also compared). Quantities: 10 m wind (u10, v10, speed) and 100 m wind
(uReconstructZonal/Meridional linearly interpolated to 100 m above ground from layer centers
of zgrid, same convention as src/mpas_meqbr/vertical.py). Sites: nearest OCEAN cell to
P0, P1 (SODAR coords), LPI, ANM-1/PPE1A. Domain: all cells.
Reports max |diff| and RMS diff (speed and components). Read-only on both run dirs.
    python compare_60x90.py <ref_dir> <prod_dir> <out_dir>
"""
import sys
from multiprocessing import get_context
from datetime import datetime, timedelta
from pathlib import Path
import numpy as np
from netCDF4 import Dataset

REF, PRD, OUT = map(Path, sys.argv[1:4]); OUT.mkdir(parents=True, exist_ok=True)
SITES = {"P0": (-2.694107, -42.554807), "P1": (-2.724877, -42.575182),
         "LPI": (-4.8789425, -37.1478801), "ANM": (-4.70467, -36.82571)}

with Dataset(PRD / "history.2021-11-01_01.00.00.nc") as d:
    lat, lon = np.degrees(d["latCell"][:]), np.degrees(d["lonCell"][:])
    lon = np.where(lon > 180, lon - 360, lon)
    zg = np.asarray(d["zgrid"][:], dtype=np.float64)
    land = np.asarray(d["landmask"][0]) if "landmask" in d.variables else None
zc = 0.5 * (zg[:, :-1] + zg[:, 1:]) - zg[:, :1]           # layer-center height AGL
k = np.clip((zc < 100.0).sum(axis=1) - 1, 0, zc.shape[1] - 2)
i = np.arange(zc.shape[0]); z0, z1 = zc[i, k], zc[i, k + 1]; w = (100.0 - z0) / (z1 - z0)
cells = {}
for s, (la, lo) in SITES.items():
    dd = (lat - la) ** 2 + ((lon - lo) * np.cos(np.radians(la))) ** 2
    if land is not None: dd = np.where(land == 0, dd, np.inf)
    cells[s] = int(np.argmin(dd))


def fields(f):
    with Dataset(f) as d:
        u10, v10 = np.asarray(d["u10"][0], np.float64), np.asarray(d["v10"][0], np.float64)
        U, V = np.asarray(d["uReconstructZonal"][0], np.float64), np.asarray(d["uReconstructMeridional"][0], np.float64)
    u100 = U[i, k] * (1 - w) + U[i, k + 1] * w; v100 = V[i, k] * (1 - w) + V[i, k + 1] * w
    return {"10m": (u10, v10), "100m": (u100, v100)}




def hour(h):
    """Speed difference (90 - 60 ranks) of one hour: per scope max|d|, sum d, sum d2, n, sum of ref speed."""
    t = datetime(2021, 11, 1) + timedelta(hours=h); tag = f"{t:%Y-%m-%d_%H}.00.00"
    a, b = fields(REF / f"history.{tag}.nc"), fields(PRD / f"history.{tag}.nc"); r = {}
    for lev in ("10m", "100m"):
        sa, sb = np.hypot(*a[lev]), np.hypot(*b[lev]); d = sb - sa
        for sc, idx in {"domain": slice(None), **cells}.items():
            x = np.atleast_1d(d[idx])
            r[sc, lev] = (float(np.abs(x).max()), float(x.sum()), float((x ** 2).sum()), x.size, float(np.atleast_1d(sa[idx]).sum()))
    return tag, r


with get_context("fork").Pool(12) as pool:
    res = pool.map(hour, range(721), chunksize=10)
hr = ["time\tlevel\tscope\tmax_abs\tbias\trms"]
for tag, r in res:
    for (sc, lev), (mx, s1, s2, n, _) in r.items():
        hr.append(f"{tag}\t{lev}\t{sc}\t{mx:.4g}\t{s1 / n:.4g}\t{(s2 / n) ** .5:.4g}")
(OUT / "compare_60x90_bias_hourly.tsv").write_text("\n".join(hr) + "\n")
out = ["Bias = mean(speed_90 - speed_60), m/s; Nov/2021, 721 h; computed in MEQ-06.9",
       "P0 and P1 share the same nearest ocean cell" if cells["P0"] == cells["P1"] else "",
       "level\tscope\tmax_abs\trms\tbias\tref_mean_speed\tbias_pct\trms_by_5_days\tbias_by_5_days"]
for lev in ("10m", "100m"):
    for sc in ["domain", *cells]:
        q = np.array([r[sc, lev] for _, r in res]); N = q[:, 3].sum()
        bl = [q[i:i + 120] for i in range(0, 720, 120)]
        rm = " ".join(f"{(b[:, 2].sum() / b[:, 3].sum()) ** .5:.2f}" for b in bl); bi = " ".join(f"{b[:, 1].sum() / b[:, 3].sum():+.2f}" for b in bl)
        ref = q[:, 4].sum() / N; bias = q[:, 1].sum() / N
        out.append(f"{lev}\t{sc}\t{q[:, 0].max():.2f}\t{(q[:, 2].sum() / N) ** .5:.3f}\t{bias:+.4f}\t{ref:.2f}\t{100 * bias / ref:+.2f}\t{rm}\t{bi}")
(OUT / "compare_60x90_bias_summary.txt").write_text("\n".join(out) + "\n"); print("\n".join(out))
