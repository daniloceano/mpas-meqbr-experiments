#!/usr/bin/env python
"""MEQ-06.7 - integrity check of the full hourly history series (read-only on run/).

1. Every hour 2021-10-21_00 .. 2023-07-01_00: file opens, number of variables, xtime matches
   the file name, and u10, v10, t2m, surface_pressure and ocean sst are finite; records min/max.
2. Hours 2022-10-16_01..05, computed twice (before the 2026-12-11 shutdown, set aside, and
   again after resuming from restart 2022-10-16_00): bitwise comparison of every variable.
    python check_history_series.py <production_dir>   -> records/history_series_check.{txt,tsv}
"""
import sys
from multiprocessing import get_context
from datetime import datetime, timedelta
from pathlib import Path
import numpy as np
from netCDF4 import Dataset

P = Path(sys.argv[1]); R = P / "run"; out = P / "records"
V = ["u10", "v10", "t2m", "surface_pressure"]


def month(ym):
    """Check every hour of one calendar month (the last one holds only 2023-07-01_00)."""
    lim = {v: [np.inf, -np.inf] for v in V + ["sst_ocean"]}
    bad, n, nvars = [], 0, {}
    mon = dict(n=0, w=0., t0=np.inf, t1=-np.inf, s0=np.inf, s1=-np.inf)
    t = max(datetime(*ym, 1), datetime(2021, 10, 21))
    while (t.year, t.month) == ym and t <= datetime(2023, 7, 1):
        tag = f"{t:%Y-%m-%d_%H}"
        try:
            with Dataset(R / f"history.{tag}.00.00.nc") as d:
                d.set_auto_mask(False)
                nvars[len(d.variables)] = nvars.get(len(d.variables), 0) + 1
                x = b"".join(d["xtime"][0]).decode().strip("\x00 ")
                if x != f"{tag}:00:00":
                    bad.append(f"{tag} xtime={x}")
                f = {v: np.asarray(d[v][0]) for v in V}
                f["sst_ocean"] = np.asarray(d["sst"][0])[np.asarray(d["landmask"][:]).reshape(-1)[-f["u10"].size:] == 0]
            for v, a in f.items():
                if not np.isfinite(a).all():
                    bad.append(f"{tag} {v} non-finite")
                lim[v][0] = min(lim[v][0], float(a.min())); lim[v][1] = max(lim[v][1], float(a.max()))
            mon["n"] += 1; mon["w"] = max(mon["w"], float(np.hypot(f["u10"], f["v10"]).max()))
            mon["t0"] = min(mon["t0"], float(f["t2m"].min())); mon["t1"] = max(mon["t1"], float(f["t2m"].max()))
            mon["s0"] = min(mon["s0"], float(f["sst_ocean"].min())); mon["s1"] = max(mon["s1"], float(f["sst_ocean"].max()))
            n += 1
        except Exception as e:  # noqa: BLE001
            bad.append(f"{tag} {type(e).__name__}: {e}")
        t += timedelta(hours=1)
    row = f"{ym[0]}-{ym[1]:02d}\t{mon['n']}\t{mon['w']:.2f}\t{mon['t0']:.2f}\t{mon['t1']:.2f}\t{mon['s0']:.2f}\t{mon['s1']:.2f}"
    return lim, bad, n, nvars, row


months = [(2021, m) for m in (10, 11, 12)] + [(2022, m) for m in range(1, 13)] + [(2023, m) for m in range(1, 8)]
lim = {v: [np.inf, -np.inf] for v in V + ["sst_ocean"]}
bad, n, nvars = [], 0, {}
rows = ["month\tfiles\tmax_wind10\tt2m_min\tt2m_max\tsst_ocean_min\tsst_ocean_max"]
with get_context("fork").Pool(16) as pool:
    for l_, b_, n_, nv_, row in pool.imap(month, months, chunksize=1):
        bad += b_; n += n_; rows.append(row)
        for k, c in nv_.items(): nvars[k] = nvars.get(k, 0) + c
        for v in lim: lim[v] = [min(lim[v][0], l_[v][0]), max(lim[v][1], l_[v][1])]

L = [f"files read: {n}/14833", f"number of variables per file: {nvars}", f"problems: {len(bad)}"] + bad[:50]
L += [f"{v}: min={a:.4g} max={b:.4g}" for v, (a, b) in lim.items()]
Q = R / "_partial_after_restart_2022-10-16_crash_20261211"
for h in range(1, 6):
    fn = f"history.2022-10-16_{h:02d}.00.00.nc"
    with Dataset(Q / fn) as a, Dataset(R / fn) as b:
        a.set_auto_mask(False); b.set_auto_mask(False)
        diff = [v for v in a.variables if np.asarray(a[v][:]).tobytes() != np.asarray(b[v][:]).tobytes()]
        L.append(f"recomputed {fn}: {len(a.variables)} variables, {len(diff)} differ {diff}")
(out / "history_series_check.txt").write_text("\n".join(L) + "\nDONE\n")
(out / "history_series_check.tsv").write_text("\n".join(rows) + "\n")
print("\n".join(L)); print("DONE")
