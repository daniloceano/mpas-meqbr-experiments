#!/usr/bin/env python
"""MEQ-07.2 — is the P1 error a matter of which grid cell represents the site?

P1 (and P0) stand on land, but MEQ-03/MEQ-07.1 compared them with the nearest
*sea* cell of the mesh, and that cell is sea only because the soil map says
"water" there (see mask_audit.py). This script scores every cell around each
profiler against the same hours and asks what changes with a real land cell.

Skill intervals: whole UTC days resampled, 2000 draws, same draws for both
members of a pair; independent months only (not 2021-11 nor 2022-10).

    python p1_representativity.py --repo <code> --data <checkout> --acc <pass dir> \
        --mask <mask_audit.npz> --out <new dir>
Writes statistics and mean cycles only; no observed hourly series.
"""
from __future__ import annotations

import argparse, importlib.util, sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

SEED, NBOOT = 20260902, 2000
SEASONS = {"DJF": [12, 1, 2], "MAM": [3, 4, 5], "JJA": [6, 7, 8], "SON": [9, 10, 11]}
P0, P1 = (-2.694107, -42.554807), (-2.724877, -42.575182)
LPI = (-4.8789425, -37.1478801)


def stats(o, m):
    e = m - o
    return dict(obs_mean=o.mean(), model_mean=m.mean(), bias=e.mean(), rmse=np.sqrt((e ** 2).mean()),
                crmse=e.std(), r=np.corrcoef(o, m)[0, 1], std_ratio=m.std() / o.std(),
                wpd_rel_bias_pct=100 * ((m ** 3).mean() / (o ** 3).mean() - 1))


def skill_ci(t, o, m, ref):
    """1 - MSE(m)/MSE(ref) with a whole-day bootstrap."""
    d = pd.factorize(t.floor("D"))[0]; nd = d.max() + 1
    a, b = np.bincount(d, (m - o) ** 2), np.bincount(d, (ref - o) ** 2)
    k = np.random.default_rng(SEED).integers(0, nd, (NBOOT, nd))
    s = 1 - a[k].sum(1) / b[k].sum(1)
    return 1 - a.sum() / b.sum(), *np.percentile(s, [2.5, 97.5])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    for n in ("repo", "data", "acc", "mask", "out"):
        ap.add_argument(f"--{n}", type=Path, required=True)
    a = ap.parse_args()
    sys.path[:0] = [str(a.repo / "src"), str(a.repo / "scripts/06_report")]
    from mpas_meqbr import era5, obs
    from mpas_meqbr.config import load_config
    spec = importlib.util.spec_from_file_location("boa", a.repo / "scripts/06_report/build_obs_availability.py")
    boa = importlib.util.module_from_spec(spec); spec.loader.exec_module(boa)
    a.out.mkdir(parents=True, exist_ok=True)
    cfg = load_config()

    mesh, mask = np.load(a.acc / "mesh.npz"), np.load(a.mask)
    cells, lat, lon, H = mesh["cells"], mesh["lat"], mesh["lon"], mesh["height"]
    parts = [np.load(p) for p in sorted(a.acc.glob("cells_????-??.npz"))]
    t = pd.DatetimeIndex(pd.to_datetime(np.concatenate([p["time"] for p in parts]), unit="s"))
    assert not t.duplicated().any()
    U, V = (np.concatenate([p[k] for p in parts]) for k in ("u", "v"))
    surf = {k: np.concatenate([p[k] for p in parts]) for k in ("hfx", "ust", "znt", "hpbl", "t2m")}
    print(f"{len(t)} hours {t[0]} .. {t[-1]}, {len(cells)} cells")

    def model(i, z):
        h = H[i]; k = int(np.clip((h < z).sum(), 1, len(h) - 1)); f = (z - h[k - 1]) / (h[k] - h[k - 1])
        return pd.Series(np.hypot(U[:, i, k - 1] * (1 - f) + U[:, i, k] * f,
                                  V[:, i, k - 1] * (1 - f) + V[:, i, k] * f), t)

    def kind(c):
        if mesh["landmask"][c]:
            return "terra"
        return "mar" if mask["fw"][c] > 0.5 else "mar_falso"

    files = [a.data / f"data/era5/era5_wind_{y}.nc" for y in (2021, 2022)]
    files += sorted((a.data / "data/era5").glob("era5_wind_????-??.nc"))
    era = xr.concat([era5._standardise(xr.open_dataset(p)) for p in files], dim="time").sortby("time").load()

    O = a.data / "data/obs"; EO = O / "EOSOLAR_P1_Maranhao_LIDAR_SODAR"
    tidy = {"P1_SODAR": (P1, boa.read_sodar_tidy(EO / "P1_SODAR.mat")),
            "P1_LiDAR": (P1, obs.read_p0_lidar(EO / "P1_LIDAR_matrix.mat")),      # 1-8 Nov 2021 only
            "P0_LiDAR": (P0, obs.read_lidar(cfg.site("P0"), a.data)),
            "LPI_LiDAR": (LPI, obs.read_lidar(cfg.site("LPI"), a.data))}
    hourly = lambda d, z: obs.to_hourly(d[d.height == z]).set_index("time").speed
    rows, cyc, shear = [], [], []
    for name, (pt, df) in tidy.items():
        ob = {z: hourly(df, z) for z in (50, 100, 150)}
        dist = 6371 * np.hypot(np.radians(lat[cells] - pt[0]), np.radians(lon[cells] - pt[1]) * np.cos(np.radians(pt[0])))
        near = np.argsort(dist)[:14]
        ref_i = next(i for i in near if mesh["landmask"][cells[i]] == 0)      # MEQ-07.1 choice
        e5 = era5.at_point(era, *pt).set_index("time").speed_100
        for z in (50, 100, 150):
            X = pd.DataFrame({"obs": ob[z]} | {int(i): model(i, z) for i in near})
            X["ERA5"] = e5
            X = X.dropna()
            ym = X.index.strftime("%Y-%m"); ind = ~ym.isin(["2021-11", "2022-10"])
            groups = {"todos": np.ones(len(X), bool), "independentes": ind}
            groups |= {s: ind & X.index.month.isin(m) for s, m in SEASONS.items()}
            for g, k in groups.items():
                d = X[k]
                if len(d) < 150:
                    continue
                hr = (d.index.hour - 3) % 24
                oc = d.obs.groupby(hr).mean()
                for c in [*map(int, near), "ERA5"]:
                    if c == "ERA5" and z != 100:
                        continue
                    mc = d[c].groupby(hr).mean()
                    r = dict(instrument=name, height_m=z, group=g, n=len(d), source="ERA5" if c == "ERA5" else "EXP03",
                             cell=-1 if c == "ERA5" else int(cells[c]), kind="" if c == "ERA5" else kind(cells[c]),
                             water_fraction=np.nan if c == "ERA5" else round(float(mask["fw"][cells[c]]), 2),
                             distance_km=np.nan if c == "ERA5" else round(float(dist[c]), 2), reference=c == ref_i)
                    r |= stats(d.obs.values, d[c].values)
                    r |= dict(cycle_r=np.corrcoef(oc, mc)[0, 1], amp_obs=np.ptp(oc), amp_model=np.ptp(mc),
                              peak_obs=int(oc.idxmax()), peak_model=int(mc.idxmax()),
                              cycle_rmse=np.sqrt(((oc - mc) ** 2).mean()))
                    if c != ref_i:
                        r["skill_vs_reference"], r["skill_ref_lo"], r["skill_ref_hi"] = skill_ci(d.index, d.obs.values, d[c].values, d[ref_i].values)
                    if c != "ERA5" and z == 100:
                        r["skill_vs_era5"], r["skill_era5_lo"], r["skill_era5_hi"] = skill_ci(d.index, d.obs.values, d[c].values, d.ERA5.values)
                    rows.append(r)
                    if g in ("independentes", *SEASONS) and z in (50, 100, 150):
                        cyc += [dict(instrument=name, height_m=z, group=g, source=r["source"], cell=r["cell"], local_hour=h, speed=v) for h, v in mc.items()]
                cyc += [dict(instrument=name, height_m=z, group=g, source="obs", cell=-1, local_hour=h, speed=v) for h, v in oc.items()] if g != "todos" else []
        # shear exponent 50-150 m from mean speeds by local hour, same hours for all
        W = pd.DataFrame({"obs50": ob[50], "obs150": ob[150]})
        for i in near:
            W[f"{i}_50"], W[f"{i}_150"] = model(i, 50), model(i, 150)
        W = W.dropna(); W = W[~W.index.strftime("%Y-%m").isin(["2021-11", "2022-10"])]
        if len(W) < 200:
            continue
        m = W.groupby((W.index.hour - 3) % 24).mean()
        for h in range(24):
            shear.append(dict(instrument=name, source="obs", cell=-1, kind="", local_hour=h, n=len(W), alpha=np.log(m.obs150[h] / m.obs50[h]) / np.log(3)))
            shear += [dict(instrument=name, source="EXP03", cell=int(cells[i]), kind=kind(cells[i]), local_hour=h, n=len(W),
                           alpha=np.log(m[f"{i}_150"][h] / m[f"{i}_50"][h]) / np.log(3)) for i in near]
    f = dict(index=False, float_format="%.4f")
    pd.DataFrame(rows).to_csv(a.out / "cell_scores.csv", **f)
    pd.DataFrame(cyc).to_csv(a.out / "cell_cycles.csv", **f)
    pd.DataFrame(shear).to_csv(a.out / "cell_shear.csv", **f)
    pd.DataFrame([dict(cell=int(c), lat=lat[c], lon=lon[c], kind=kind(c), water_fraction=round(float(mask["fw"][c]), 2),
                       z0_mean_m=surf["znt"][:, i].mean(), hfx_mean=surf["hfx"][:, i].mean(), hfx_p95=np.percentile(surf["hfx"][:, i], 95),
                       hpbl_mean=surf["hpbl"][:, i].mean(), t2m_diurnal_K=np.ptp(pd.Series(surf["t2m"][:, i]).groupby(t.hour).mean()))
                  for i, c in enumerate(cells)]).to_csv(a.out / "cells.csv", index=False, float_format="%.5f")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
