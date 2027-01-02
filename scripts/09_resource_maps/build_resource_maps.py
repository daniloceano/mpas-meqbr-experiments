#!/usr/bin/env python
"""MEQ-07.2 — resource maps of the EXP03 production and of ERA5, same hours.

Uses the monthly sums written by accumulate_domain_wind.py (2021-11 .. 2023-06)
and the ERA5 hourly files. Every calendar month counts once: months simulated
twice (Nov–Jun) are averaged over the two years first, so the annual and the
seasonal maps are balanced although the 20 months are not.

Fields at 100 m above ground: mean speed, wind power density (rho = 1.225),
capacity factor of an idealised 15 MW curve (no losses), directional constancy
and amplitude of the mean diurnal cycle; plus EXP03 − ERA5.

    python build_resource_maps.py --repo <code> --data <checkout> --acc <pass dir> \
        --mask <mask_audit.npz> --out <new dir> [--allow-partial]
"""
from __future__ import annotations

import argparse, json, sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr
from scipy.spatial import cKDTree

RHO, BINS = 1.225, 80
EXTENT, RES = (-46.5, -33.5, -7.5, 1.0), 0.04
PERIODS = {"ano": list(range(1, 13)), "DJF": [12, 1, 2], "MAM": [3, 4, 5], "JJA": [6, 7, 8], "SON": [9, 10, 11]}
#        label, unit, colour map, sea only, difference (relative?)
FIELDS = {"wpd": ("Densidade de potência a 100 m", "W/m²", "lipari", True, True),
          "speed": ("Velocidade média a 100 m", "m/s", "batlow", False, False),
          "cf": ("Fator de capacidade ideal a 100 m", "%", "lipari", True, False),
          "amp": ("Amplitude do ciclo diurno a 100 m", "m/s", "lajolla", False, False),
          "const": ("Constância direcional a 100 m", "0 a 1", "devon_r", False, False)}
POINTS = {"P0": (-2.694107, -42.554807), "P1": (-2.724877, -42.575182),
          "LPI": (-4.8789425, -37.1478801), "ANM": (-4.70467, -36.82571)}
SECTORS = {"PA–MA (46,5–44° O)": (-46.5, -44.0), "MA (44–41,9° O)": (-44.0, -41.9), "PI (41,9–41,2° O)": (-41.9, -41.2),
           "CE (41,2–37,25° O)": (-41.2, -37.25), "RN norte (37,25–35,3° O)": (-37.25, -35.3)}
BANDS = [(0, 20), (20, 50), (50, 100), (100, 200)]


def power(v):
    return np.where((v < 3) | (v > 25), 0.0, np.clip((v ** 3 - 27) / (10.59 ** 3 - 27), 0, 1))


CF_BIN = power((np.arange(BINS) + 0.5) / 2)


def derive(x):
    """Monthly mean sums -> maps. x holds hour x point means of s, s3, u, v and cf."""
    s, n = x["s"], x["u"].mean(0)
    return dict(speed=s.mean(0), wpd=0.5 * RHO * x["s3"].mean(0), cf=100 * x["cf"], amp=np.ptp(s, axis=0),
                const=np.hypot(n, x["v"].mean(0)) / s.mean(0))


def balanced(by_month, months):
    """Mean over years of each calendar month, then over calendar months."""
    out = {}
    for k in ("s", "s3", "u", "v", "cf"):
        out[k] = np.mean([np.mean([m[k] for key, m in by_month.items() if int(key[5:]) == c], axis=0) for c in months], axis=0)
    return out


def xyz(la, lo):
    la, lo = np.radians(la), np.radians(lo)
    return 6371 * np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    for n in ("repo", "data", "acc", "mask", "out"):
        ap.add_argument(f"--{n}", type=Path, required=True)
    ap.add_argument("--allow-partial", action="store_true", help="test on the months already written")
    ap.add_argument("--last", default="2023-06", help="last complete month (YYYY-MM); every month from 2021-11 to it must exist")
    a = ap.parse_args()
    sys.path.insert(0, str(a.repo / "src"))
    from mpas_meqbr import era5, plotting, sci_colormaps
    from PIL import Image
    (a.out / "layers").mkdir(parents=True, exist_ok=True)
    mesh, mask = np.load(a.acc / "mesh.npz"), np.load(a.mask)
    lat, lon, area = mesh["lat"], mesh["lon"], mask["area_m2"] / 1e6
    assert np.array_equal(mesh["landmask"], mask["landmask"]), "mask of another mesh"
    truesea, turned = (mesh["landmask"] == 0) & ~mask["turned"], mask["turned"]

    X, qc = {}, []
    want = pd.period_range("2021-11", a.last, freq="M").astype(str)
    for m in want:
        p = a.acc / f"maps_{m}.npz"
        if not p.exists():
            if a.allow_partial:
                continue
            raise SystemExit(f"{p} missing")
        d = np.load(p); n = d["n"]
        nh = pd.Period(m).days_in_month
        assert (n == nh).all(), f"{m}: incomplete hours"
        h = d["hist_100"]
        assert (h.sum(1) == n.sum()).all()
        X[m] = {k: d[f"{k}_100"] / n[:, None] for k in ("s", "s3", "u", "v")} | {"cf": (h @ CF_BIN / n.sum()).astype("f4")}
        X[m]["s10"] = (d["s_10"] / n[:, None]).astype("f4")
        qc.append(dict(month=m, hours=int(n.sum()), sea_mean_100m=np.average(X[m]["s"].mean(0)[truesea], weights=area[truesea]),
                       max_hist_speed=float(np.flatnonzero(h.sum(0))[-1] / 2 + .5)))
    files = [a.data / f"data/era5/era5_wind_{y}.nc" for y in (2021, 2022)] + sorted((a.data / "data/era5").glob("era5_wind_????-??.nc"))
    E, grid = {}, None
    for f in files:
        ds = era5._standardise(xr.open_dataset(f))
        t = pd.DatetimeIndex(ds.time.values); names = [v for v in ds.data_vars if "100" in v]
        uname, vname = next(v for v in names if v.startswith("u")), next(v for v in names if v.startswith("v"))
        for m in sorted(set(t.strftime("%Y-%m")) & set(X)):
            q = ds.isel(time=np.flatnonzero(t.strftime("%Y-%m") == m)); hr = pd.DatetimeIndex(q.time.values).hour
            assert len(hr) == pd.Period(m).days_in_month * 24 and m not in E, f"ERA5 {m}"
            u, v = q[uname].values, q[vname].values; s = np.hypot(u, v)
            g = lambda z: np.stack([z[hr == h].mean(0) for h in range(24)])
            E[m] = dict(s=g(s), s3=g(s ** 3), u=g(u), v=g(v), cf=power(s).mean(0))
            grid = (ds.lat.values, ds.lon.values) if "lat" in ds.coords else (ds.latitude.values, ds.longitude.values)
    missing = sorted(set(X) - set(E)); assert not missing, missing
    elat, elon = grid
    print(f"{len(X)} months, ERA5 grid {len(elat)}x{len(elon)}")

    def bilinear(z, la, lo):
        o = np.argsort(elat)
        da = xr.DataArray(z[o], coords={"y": elat[o], "x": elon}, dims=("y", "x"))
        return da.interp(y=xr.DataArray(la, dims="p"), x=xr.DataArray(lo, dims="p")).values

    glat, glon = np.arange(EXTENT[2], EXTENT[3] + 1e-9, RES), np.arange(EXTENT[0], EXTENT[1] + 1e-9, RES)
    LA, LO = np.meshgrid(glat, glon, indexing="ij")
    tree = cKDTree(xyz(lat, lon)); dist, near = tree.query(xyz(LA.ravel(), LO.ravel()))
    dist, near = dist.reshape(LA.shape), near.reshape(LA.shape)
    en = np.abs(LA.ravel()[:, None] - elat).argmin(1), np.abs(LO.ravel()[:, None] - elon).argmin(1)
    shown = dist <= 0.7 * np.sqrt(area * 2 / 3 ** .5)[near]        # inside the nearest hexagon: spacing grows away from the coast
    have = {int(m[5:]) for m in X}
    periods = {k: v for k, v in PERIODS.items() if set(v) <= have} or {"ano": sorted(have)}
    F = {p: (derive(balanced(X, c)), derive(balanced(E, c))) for p, c in periods.items()}
    box = (lon >= EXTENT[0]) & (lon <= EXTENT[1]) & (lat >= EXTENT[2]) & (lat <= EXTENT[3])
    entries = []
    sea_g = truesea[near]

    def save(name, z, cmap, lo, hi, alpha):
        rgb = plotting.get_cmap(cmap)(np.clip((z - lo) / (hi - lo), 0, 1))
        rgb[..., 3] = np.where(np.isfinite(z) & alpha, 1, 0)
        im = Image.fromarray((rgb[::-1] * 255).round().astype("u1"), "RGBA").quantize(200, method=Image.Quantize.FASTOCTREE)
        im.save(a.out / "layers" / name, optimize=True)

    for v, (label, unit, cmap, sea_only, rel) in FIELDS.items():
        keep = box & truesea
        pool = np.concatenate([F[p][0][v][keep] for p in F] + [bilinear(F[p][1][v], lat[keep], lon[keep]) for p in F])
        lo, hi = np.nanpercentile(pool, [1, 99])
        diff = {}
        for p, (x, e) in F.items():
            d = x[v][near] - bilinear(e[v], LA.ravel(), LO.ravel()).reshape(LA.shape)
            diff[p] = 100 * d / bilinear(e[v], LA.ravel(), LO.ravel()).reshape(LA.shape) if rel else d
        lim = np.nanpercentile(np.abs(np.concatenate([d[sea_g & shown] for d in diff.values()])), 98)
        al = shown & (sea_g if sea_only else True)
        for p, (x, e) in F.items():
            for src, z, c, l0, l1, un in (("EXP03", x[v][near], cmap, lo, hi, unit),
                                          ("ERA5", e[v][en].reshape(LA.shape), cmap, lo, hi, unit),
                                          ("DIF", diff[p], "vik", -lim, lim, "%" if rel else {"%": "pontos percentuais"}.get(unit, unit))):
                name = f"{v}_{src}_{p}.png"
                save(name, z, c, l0, l1, al)
                entries.append(dict(variable=v, period=p, source=src, file=name, label=label, unit=un, vmin=float(l0), vmax=float(l1),
                                    extent=EXTENT, stops=[s["colour"] for s in sci_colormaps.stops(c, 24)]))
    flag = np.zeros((*LA.shape, 4), "u1"); flag[turned[near] & shown] = (214, 39, 119, 255)
    Image.fromarray(flag[::-1], "RGBA").quantize(4, method=Image.Quantize.FASTOCTREE).save(a.out / "layers/mar_ficticio.png", optimize=True)
    (a.out / "layers.json").write_text(json.dumps(dict(months=list(X), periods={k: v for k, v in periods.items()}, entries=entries), ensure_ascii=False))

    # --- statistics over the sea, by distance to real land and by sector
    land = cKDTree(xyz(lat[~truesea], lon[~truesea])); dc = land.query(xyz(lat, lon))[0]
    rows = []
    for sec, (w, e_) in {"Toda a área do mapa": (EXTENT[0], -35.0), **SECTORS}.items():
        for b0, b1 in BANDS:
            k = box & truesea & (lon >= w) & (lon < e_) & (dc > b0) & (dc <= b1) & (lat > -5.3)
            if k.sum() < 10:
                continue
            for p, (x, e) in F.items():
                r = dict(sector=sec, band_km=f"{b0}–{b1}", period=p, cells=int(k.sum()), area_km2=area[k].sum())
                for v in ("speed", "wpd", "cf", "amp"):
                    q = bilinear(e[v], lat[k], lon[k])
                    r[f"{v}_exp03"], r[f"{v}_era5"] = np.average(x[v][k], weights=area[k]), np.average(q, weights=area[k])
                r["wpd_exp03_p10"], r["wpd_exp03_p90"] = np.percentile(x["wpd"][k], [10, 90])
                r["wpd_diff_pct"] = 100 * (r["wpd_exp03"] / r["wpd_era5"] - 1)
                rows.append(r)
    fm = dict(index=False, float_format="%.3f")
    pd.DataFrame(rows).to_csv(a.out / "sea_band_statistics.csv", **fm)
    # --- what the fictitious sea does to the coast: same distance to real sea, land kept vs land turned into sea
    ds_ = cKDTree(xyz(lat[truesea], lon[truesea])).query(xyz(lat, lon))[0]
    ann = balanced(X, periods[next(iter(periods))]); y = derive(ann)
    s10 = np.mean([np.mean([m["s10"] for k_, m in X.items() if int(k_[5:]) == c], axis=0) for c in periods[next(iter(periods))]], axis=0)
    rows = []
    for b0, b1 in ((0, 8), (8, 16), (16, 30)):
        for nm, k in (("terra mantida", mesh["landmask"] == 1), ("terra virou mar", turned)):
            k = k & box & (ds_ > b0) & (ds_ <= b1) & (lon < -36)
            rows.append(dict(km_to_sea=f"{b0}–{b1}", group=nm, cells=int(k.sum()), speed_100m=y["speed"][k].mean(), speed_10m=s10.mean(0)[k].mean(),
                             amp_100m=y["amp"][k].mean(), wpd_100m=y["wpd"][k].mean()))
    pd.DataFrame(rows).to_csv(a.out / "mask_effect_coast.csv", **fm)
    pt = []
    for k, (la, lo_) in POINTS.items():
        c = np.where(mesh["landmask"] == 0, np.hypot(lat - la, lon - lo_), 9e9).argmin()
        for p, (x, e) in F.items():
            pt.append(dict(point=k, cell=int(c), period=p, **{f"{v}_exp03": x[v][c] for v in FIELDS}, **{f"{v}_era5": bilinear(e[v], [la], [lo_])[0] for v in FIELDS}))
    pd.DataFrame(pt).to_csv(a.out / "point_values.csv", **fm)
    pd.DataFrame(qc).to_csv(a.out / "months.csv", **fm)
    print(pd.DataFrame(qc).round(2).to_string(index=False)); print(pd.read_csv(a.out / "mask_effect_coast.csv").to_string(index=False))
    sz = sum(f.stat().st_size for f in (a.out / "layers").glob("*.png")); print(f"{len(entries)} layers, {sz / 1e6:.2f} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
