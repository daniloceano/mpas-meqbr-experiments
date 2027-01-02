#!/usr/bin/env python
"""MEQ-07.2 — cells and 1 km land-use water around P0/P1, for the page's local map.

    python export_local_geometry.py --static <mesh.static.nc> --geog <WPS_GEOG> --mask <mask_audit.npz> --out <file.json>
"""
import argparse, json
from pathlib import Path

import numpy as np
from netCDF4 import Dataset

BOX = (-42.80, -42.34, -2.92, -2.56)            # lon0, lon1, lat0, lat1
N, D = 1200, 1 / 120.0

ap = argparse.ArgumentParser()
for n in ("static", "geog", "mask", "out"):
    ap.add_argument(f"--{n}", type=Path, required=True)
a = ap.parse_args()
m = np.load(a.mask)
deg = lambda x: (np.degrees(x) + 180) % 360 - 180
with Dataset(a.static) as d:
    d.set_auto_mask(False)
    lat, lon = np.degrees(d["latCell"][:]), deg(d["lonCell"][:])
    vla, vlo = np.degrees(d["latVertex"][:]), deg(d["lonVertex"][:])
    voc, ne = d["verticesOnCell"][:], d["nEdgesOnCell"][:]
k = np.flatnonzero((lon > BOX[0] - .05) & (lon < BOX[1] + .05) & (lat > BOX[2] - .05) & (lat < BOX[3] + .05))
cells = [dict(id=int(c), lat=round(float(lat[c]), 4), lon=round(float(lon[c]), 4), fw=round(float(m["fw"][c]), 2),
              kind="terra" if m["landmask"][c] else ("mar_ficticio" if m["turned"][c] else "mar"),
              poly=[[round(float(vlo[v - 1]), 4), round(float(vla[v - 1]), 4)] for v in voc[c, :ne[c]]]) for c in k]
js = np.arange(round((BOX[2] + 89.99583) / D), round((BOX[3] + 89.99583) / D) + 1)
is_ = np.arange(round((BOX[0] + 179.99583) / D), round((BOX[1] + 179.99583) / D) + 1)
assert len(set(js // N)) == 1 and len(set(is_ // N)) == 1, "box spans two tiles"
tj, ti = js[0] // N, is_[0] // N
T = np.fromfile(a.geog / "modis_landuse_20class_30s" / f"{ti * N + 1:05d}-{(ti + 1) * N:05d}.{tj * N + 1:05d}-{(tj + 1) * N:05d}", "u1").reshape(N, N)
W = T[np.ix_(js % N, is_ % N)] == 17
runs = []                                        # one rectangle per run of water pixels
for r, row in enumerate(W):
    e = np.flatnonzero(np.diff(np.r_[0, row.astype(int), 0]))
    runs += [[round(float(is_[s] * D - 179.99583 - D / 2), 4), round(float(is_[t - 1] * D - 179.99583 + D / 2), 4),
              round(float(js[r] * D - 89.99583), 4)] for s, t in zip(e[::2], e[1::2])]
a.out.write_text(json.dumps(dict(box=BOX, dy=round(D, 5), cells=cells, water=runs), separators=(",", ":")))
print(len(cells), "cells", len(runs), "water runs", a.out.stat().st_size)
