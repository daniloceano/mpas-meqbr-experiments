#!/usr/bin/env python
"""MEQ-07.2 — build a static.nc whose land cells are not turned into sea by the soil map.

``init_atmosphere`` turns a cell into water whenever its dominant *soil* category
is water (14), even if its dominant *land use* is land. Two steps:

  geog   write a copy of the 30" soil tiles that cover the mesh with water (14)
         replaced by loam (6); every other dataset is a symlink. The unmodified
         executable, run on it, yields a "donor" static file whose mask follows
         land use alone, with snow albedo, soil temperature and greenness computed
         by MPAS itself for the recovered cells.
  merge  copy the original static.nc and, only in the cells that are sea in the
         original and land in the donor, take the donor's values. Soil category:
         most frequent non-water soil among the cell's own pixels; if none, that of
         the nearest original land cell. Every other cell stays bit-identical.

    python corrected_static.py geog  --static S --geog WPS_GEOG --out NEW_GEOG
    python corrected_static.py merge --static S --geog WPS_GEOG --donor D --out NEW_STATIC
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from netCDF4 import Dataset
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "09_resource_maps"))
from mask_audit import D, N, WATER_SOIL, mosaic, xyz  # noqa: E402

SOIL_DIR, LOAM = "soiltype_top_30s", 6
LAND_FIELDS = ("landmask", "ivgtyp", "isltyp", "snoalb", "soiltemp", "greenfrac", "shdmin", "shdmax", "albedo12m",
               "soilcomp", "soilcl1", "soilcl2", "soilcl3", "soilcl4")


def tiles(lat, lon):
    j = [int((v + 90) / D) // N for v in (lat.min() - .5, lat.max() + .5)]
    i = [int((v + 180) / D) // N for v in (lon.min() - .5, lon.max() + .5)]
    return *j, *i


def coords(path):
    with Dataset(path) as d:
        d.set_auto_mask(False)
        return np.degrees(d["latCell"][:]), (np.degrees(d["lonCell"][:]) + 180) % 360 - 180


def geog(a):
    j0, j1, i0, i1 = tiles(*coords(a.static))
    a.out.mkdir(parents=True)
    for p in a.geog.iterdir():
        if p.name != SOIL_DIR:
            (a.out / p.name).symlink_to(p.resolve())
    (a.out / SOIL_DIR).mkdir()
    edit = {f"{i * N + 1:05d}-{(i + 1) * N:05d}.{j * N + 1:05d}-{(j + 1) * N:05d}"
            for j in range(j0, j1 + 1) for i in range(i0, i1 + 1)}
    n = 0
    for p in (a.geog / SOIL_DIR).iterdir():
        t = a.out / SOIL_DIR / p.name
        if p.name in edit:
            x = np.fromfile(p, "u1"); w = x == WATER_SOIL; x[w] = LOAM; x.tofile(t); n += int(w.sum())
        else:
            t.symlink_to(p.resolve())
    print(f"{len(edit)} tiles rewritten, {n} water pixels replaced")


def own_soil(cells, lat, lon, geog_dir):
    """Most frequent non-water soil among each cell's pixels (0 where there is none)."""
    j0, j1, i0, i1 = tiles(lat[cells], lon[cells])
    so = mosaic(geog_dir / SOIL_DIR, j0, j1, i0, i1)
    gy = (np.arange(so.shape[0]) + j0 * N) * D - 89.99583
    gx = (np.arange(so.shape[1]) + i0 * N) * D - 179.99583
    tree, sel = cKDTree(xyz(lat, lon)), np.full(len(lat), -1)
    sel[cells] = np.arange(len(cells))
    c = np.zeros((len(cells), 17), int)
    for s in range(0, len(gy), 300):
        la, lo = np.meshgrid(gy[s:s + 300], gx, indexing="ij")
        dist, k = tree.query(xyz(la.ravel(), lo.ravel()), distance_upper_bound=0.0012)
        ok = np.isfinite(dist); m = sel[k[ok]]; v = np.minimum(so[s:s + 300].ravel()[ok], 16)
        np.add.at(c, (m[m >= 0], v[m >= 0]), 1)
    c[:, [0, WATER_SOIL]] = 0
    return np.where(c.sum(1) > 0, c.argmax(1), 0)


def merge(a):
    if a.out.exists():
        raise SystemExit(f"REFUSE: {a.out} exists")
    lat, lon = coords(a.static)
    with Dataset(a.static) as o, Dataset(a.donor) as d:
        o.set_auto_mask(False); d.set_auto_mask(False)
        lo, ld = np.ravel(o["landmask"][:]), np.ravel(d["landmask"][:])
        so = np.ravel(o["isltyp"][:])
        fields = [f for f in LAND_FIELDS if f in o.variables and f in d.variables]
        # which cell fields differ between the two files at all, and where
        seen = {}
        for v in o.variables:
            if v in d.variables and "nCells" in o[v].dimensions and o[v].dtype != "S1":
                x, y = np.ma.filled(o[v][:]), np.ma.filled(d[v][:]); ax = o[v].dimensions.index("nCells")
                df = np.moveaxis(x != y, ax, 0).reshape(len(lat), -1).any(1)
                seen[v] = df
    back = (lo == 0) & (ld == 1)
    if ((lo == 1) & (ld == 0)).any():
        raise SystemExit("REFUSE: the donor has sea where the original has land")
    for v, df in seen.items():
        if df.any():
            print(f"  donor x original, {v}: {df.sum()} cells differ, {(df & ~back).sum()} outside the recovered ones")
    only = {v for v, df in seen.items() if (df & back).any()}
    gwd = {v for v in only if v in ("var2d", "con") or v.startswith(("oa", "ol"))}     # donor is run without GWD
    if only - set(fields) - gwd:
        raise SystemExit(f"REFUSE: mask-dependent fields not handled: {sorted(only - set(fields) - gwd)}")
    cells = np.flatnonzero(back)
    soil = own_soil(cells, lat, lon, a.geog); rule = np.where(soil > 0, "own pixels", "nearest land cell")
    land = np.flatnonzero((lo == 1) & (so != WATER_SOIL))
    near = land[cKDTree(xyz(lat[land], lon[land])).query(xyz(lat[cells], lon[cells]))[1]]
    soil = np.where(soil > 0, soil, so[near])
    tmp = a.out.with_suffix(".part"); shutil.copyfile(a.static, tmp)
    with Dataset(tmp, "r+") as n, Dataset(a.donor) as d:
        n.set_auto_mask(False); d.set_auto_mask(False)
        for f in fields:
            x = n[f][:]; ax = n[f].dimensions.index("nCells"); x = np.moveaxis(x, ax, 0)
            x[cells] = soil.reshape((-1,) + (1,) * (x.ndim - 1)) if f == "isltyp" else np.moveaxis(d[f][:], ax, 0)[cells]
            n[f][:] = np.moveaxis(x, 0, ax)
        lu = np.ravel(n["ivgtyp"][:])[cells]
    with Dataset(a.static) as o, Dataset(tmp) as n:
        o.set_auto_mask(False); n.set_auto_mask(False)
        for v in o.variables:
            x, y = o[v][:], n[v][:]
            if v not in fields:
                assert np.array_equal(x, y) or x.tobytes() == y.tobytes(), v
                continue
            ax = o[v].dimensions.index("nCells")
            df = np.moveaxis(x != y, ax, 0).reshape(len(lat), -1).any(1)
            assert not (df & ~back).any(), v
            print(f"  corrected x original, {v}: {df.sum()} cells changed, 0 outside the recovered ones")
        st, lm = np.ravel(n["isltyp"][:]), np.ravel(n["landmask"][:])
        assert (st[cells] != WATER_SOIL).all() and (lm[cells] == 1).all() and (lu != 17).all()
    tmp.rename(a.out)
    t = pd.DataFrame(dict(cell=cells, lat=lat[cells], lon=lon[cells], landuse=lu, soil=soil, soil_rule=rule))
    t.to_csv(a.out.parent / "recovered_cells.csv", index=False, float_format="%.4f")
    print(f"{len(cells)} cells back to land; soil from: {t.soil_rule.value_counts().to_dict()}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sp = ap.add_subparsers(dest="cmd", required=True)
    for c in ("geog", "merge"):
        p = sp.add_parser(c)
        for n in ("static", "geog", "out") + (("donor",) if c == "merge" else ()):
            p.add_argument(f"--{n}", type=Path, required=True)
    a = ap.parse_args()
    {"geog": geog, "merge": merge}[a.cmd](a)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
