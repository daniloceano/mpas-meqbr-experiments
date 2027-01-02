#!/usr/bin/env python
"""MEQ-07.2 — compare a mesh's land/sea mask with the 1 km data it was built from.

``init_atmosphere`` (mpas_init_atm_static.F, "CORRECT INCONSISTENT SOIL AND LAND
USE DATA") turns a cell into water whenever its dominant *soil* category is water
(14), even if its dominant *land use* is land. This script counts, for every
Voronoi cell, the 30" MODIS land-use and soil pixels inside it, and lists the
cells that the rule turned into sea. Read only.

    python mask_audit.py --static <mesh.static.nc> --geog <WPS_GEOG> --out <new dir> [--sites <config/sites.yaml>]
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from netCDF4 import Dataset
from scipy.spatial import cKDTree

N, D = 1200, 1 / 120.0                 # tile size and spacing of the 30" WPS tiles
WATER_LU, WATER_SOIL = 17, 14
EXTRA = {"P1": (-2.724877, -42.575182), "ANM": (-4.70467, -36.82571)}


def xyz(la, lo):
    la, lo = np.radians(la), np.radians(lo)
    return np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)]


def mosaic(folder: Path, j0, j1, i0, i1):
    A = np.zeros(((j1 - j0 + 1) * N, (i1 - i0 + 1) * N), "u1")
    for j in range(j0, j1 + 1):
        for i in range(i0, i1 + 1):
            f = folder / f"{i * N + 1:05d}-{(i + 1) * N:05d}.{j * N + 1:05d}-{(j + 1) * N:05d}"
            A[(j - j0) * N:(j - j0 + 1) * N, (i - i0) * N:(i - i0 + 1) * N] = np.fromfile(f, "u1").reshape(N, N)
    return A


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    for n in ("static", "geog", "out"):
        ap.add_argument(f"--{n}", type=Path, required=True)
    ap.add_argument("--sites", type=Path)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    with Dataset(a.static) as d:
        d.set_auto_mask(False)
        lat = np.degrees(d["latCell"][:]); lon = (np.degrees(d["lonCell"][:]) + 180) % 360 - 180
        lm, iv, so, ter, area = (np.ravel(d[k][:]) for k in ("landmask", "ivgtyp", "isltyp", "ter", "areaCell"))
        area = area * (6371229.0 ** 2 if area.max() < 1 else 1)
    nc = len(lat)
    j0, j1 = (int((v + 90) / D) // N for v in (lat.min() - .1, lat.max() + .1))
    i0, i1 = (int((v + 180) / D) // N for v in (lon.min() - .1, lon.max() + .1))
    LU = mosaic(a.geog / "modis_landuse_20class_30s", j0, j1, i0, i1)
    SO = mosaic(a.geog / "soiltype_top_30s", j0, j1, i0, i1)
    gy = (np.arange(LU.shape[0]) + j0 * N) * D - 89.99583
    gx = (np.arange(LU.shape[1]) + i0 * N) * D - 179.99583
    tree = cKDTree(xyz(lat, lon))
    clu, cso = np.zeros((nc, 21), "i4"), np.zeros((nc, 17), "i4")
    for s in range(0, len(gy), 300):
        la, lo = np.meshgrid(gy[s:s + 300], gx, indexing="ij")
        dist, k = tree.query(xyz(la.ravel(), lo.ravel()), distance_upper_bound=0.0012)
        ok = np.isfinite(dist); k = k[ok]
        clu += np.bincount(k * 21 + LU[s:s + 300].ravel()[ok], minlength=nc * 21).reshape(nc, 21)
        cso += np.bincount(k * 17 + np.minimum(SO[s:s + 300].ravel()[ok], 16), minlength=nc * 17).reshape(nc, 17)
    npx = clu.sum(1)
    fw = clu[:, WATER_LU] / np.maximum(npx, 1)
    dom, doms = clu.argmax(1), cso.argmax(1)
    sea = lm == 0
    turned = sea & (fw <= 0.5)
    np.savez_compressed(a.out / "mask_audit.npz", fw=fw.astype("f4"), dominant_landuse=dom, dominant_soil=doms,
                        landmask=lm, turned=turned, lat=lat, lon=lon, terrain=ter, area_m2=area)
    pd.DataFrame(dict(cell=np.flatnonzero(turned), lat=lat[turned], lon=lon[turned], water_fraction=fw[turned],
                      dominant_landuse=dom[turned], dominant_soil=doms[turned], terrain_m=ter[turned])) \
        .to_csv(a.out / "cells_turned_into_sea.csv", index=False, float_format="%.4f")
    summ = {"cells": nc, "sea_in_mesh": sea.sum(), "land_in_mesh": (~sea).sum(),
            "sea_in_mesh_land_in_source": turned.sum(), "of_these_without_any_water_pixel": (turned & (fw == 0)).sum(),
            "of_these_with_dominant_land_class": (turned & (dom != WATER_LU)).sum(),
            "of_these_with_dominant_soil_water": (turned & (doms == WATER_SOIL)).sum(),
            "area_km2_sea_in_mesh_land_in_source": area[turned].sum() / 1e6,
            "land_in_mesh_sea_in_source": (~sea & (fw > .5)).sum(), "median_pixels_per_cell": np.median(npx)}
    pd.Series(summ, name="value").rename_axis("item").to_csv(a.out / "mask_summary.csv")
    print(pd.Series(summ).to_string())
    pts = []
    if a.sites:
        c = yaml.safe_load(a.sites.read_text())
        pts = [(k, v["lat"], v["lon"], "mar") for k, v in c["primary"].items()] + [(k, *v, "mar") for k, v in EXTRA.items()]
        pts += [(f"{s['id']} {s['name']}", s["lat"], s["lon"], "terra") for s in c["surface"]["stations"]]
    rows = []
    for name, la, lo, want in pts:
        r = 6371 * np.hypot(np.radians(lat - la), np.radians(lon - lo) * np.cos(np.radians(la)))
        j, i = int(round((la - gy[0]) / D)), int(round((lo - gx[0]) / D))
        W = LU[j - 30:j + 31, i - 30:i + 31] == WATER_LU
        yy, xx = np.meshgrid(gy[j - 30:j + 31], gx[i - 30:i + 31], indexing="ij")
        rp = 6371 * np.hypot(np.radians(yy - la), np.radians(xx - lo) * np.cos(np.radians(la)))
        here = LU[j, i] == WATER_LU
        other = rp[~W] if here else rp[W]
        near, used = r.argmin(), np.where(sea if want == "mar" else ~sea, r, 1e9).argmin()
        rows.append(dict(site=name, lat=la, lon=lo, pixel_landuse=int(LU[j, i]), site_surface_1km="mar" if here else "terra",
                         km_to_other_surface=round(float(other.min()), 1) if other.size else np.nan,
                         nearest_cell=near, nearest_cell_mesh="terra" if lm[near] else "mar", nearest_cell_water_fraction=round(fw[near], 2),
                         cell_used=used, cell_used_km=round(r[used], 2), cell_used_mesh="terra" if lm[used] else "mar",
                         cell_used_water_fraction=round(fw[used], 2), cell_used_turned_into_sea=bool(turned[used])))
    if rows:
        t = pd.DataFrame(rows).drop_duplicates("site"); t.to_csv(a.out / "site_surface.csv", index=False)
        print(t.drop(columns=["lat", "lon"]).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
