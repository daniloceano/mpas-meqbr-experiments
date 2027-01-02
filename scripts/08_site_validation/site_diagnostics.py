#!/usr/bin/env python
"""MEQ-07 dashboard — site diagnostics for exploration, validation, added value and resource.

Reads the EXP03 series already extracted by ``extract_exp03_sites.py``, the observations
and whatever hourly ERA5 exists, and writes ONE JSON of statistics (no hourly
observation is written). Model history files are not opened. Same QC and hourly
pairing as MEQ-04/MEQ-07.1. Missing ERA5 months are tolerated and reported.

    python site_diagnostics.py --repo <code> --data <checkout with data/> \
        --series <dir with part_*.nc> --out <file.json>

Definitions
  scale      non-overlapping block means (>= 80 % of hours valid) of 1 h ... 7 d
  rival      leave-one-month-out correction: the speed of month m is multiplied by
             mean(obs)/mean(model) of all OTHER months, for EXP03 and ERA5 alike
  spectrum   Welch/Hann on 240 h segments with < 5 % gaps (linear fill), same hours
             for every source; f*S(f) in m2 s-2
  overlap    Perkins skill: sum of min(histograms), 1 m/s bins
  weibull    k = (sd/mean)^-1.086, A = mean/Gamma(1+1/k)
  cf         idealised 15 MW curve (IEA-15-240-RWT: 3 / 10.59 / 25 m/s, cubic up to
             rated), no wakes, losses or density correction
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from math import gamma
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

SEASONS = {"DJF": [12, 1, 2], "MAM": [3, 4, 5], "JJA": [6, 7, 8], "SON": [9, 10, 11]}
SCALES = [1, 3, 6, 12, 24, 72, 168]
CLASSES = [0, 4, 8, 12, 99]
RHO = 1.225


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def r(x, d=3):
    """Round to JSON-safe numbers (None for non-finite)."""
    if isinstance(x, dict):
        return {k: r(v, d) for k, v in x.items()}
    if isinstance(x, (list, tuple, np.ndarray, pd.Series)):
        return [r(v, d) for v in x]
    if isinstance(x, (float, np.floating)):
        return round(float(x), d) if np.isfinite(x) else None
    if isinstance(x, np.integer):
        return int(x)
    return x


def power(v):
    """Capacity factor of the idealised turbine, 0-1."""
    v = np.asarray(v, float)
    p = np.clip((v ** 3 - 3.0 ** 3) / (10.59 ** 3 - 3.0 ** 3), 0, 1)
    return np.where(np.isnan(v), np.nan, np.where((v < 3) | (v > 25), 0, p))


def dist(v):
    m, s = v.mean(), v.std()
    k = (s / m) ** -1.086
    h = np.histogram(v, np.arange(0, 31))[0] / len(v)
    return dict(n=len(v), mean=m, sd=s, k=k, A=m / gamma(1 + 1 / k), wpd=0.5 * RHO * (v ** 3).mean(),
                p10=np.percentile(v, 10), p50=np.percentile(v, 50), p90=np.percentile(v, 90),
                cf=float(power(v).mean()), below3=(v < 3).mean(), rated=((v >= 10.59) & (v <= 25)).mean(),
                hist=h)


def rose(spd, direc):
    ok = np.isfinite(spd) & np.isfinite(direc)
    s, d = spd[ok], direc[ok]
    if len(s) < 200:
        return None
    sec = (np.floor((d + 11.25) / 22.5).astype(int)) % 16
    return [[float(((sec == i) & (s >= a) & (s < b)).mean()) for i in range(16)]
            for a, b in zip(CLASSES[:-1], CLASSES[1:])]


def err(o, m):
    e = m - o
    return dict(n=len(o), bias=e.mean(), rmse=np.sqrt((e ** 2).mean()), crmse=e.std(),
                r=np.corrcoef(o, m)[0, 1], wpd_bias_pct=100 * ((m ** 3).mean() / (o ** 3).mean() - 1))


def by_hour(t, v):
    return pd.Series(v, index=(t + pd.Timedelta(hours=-3)).hour).groupby(level=0).mean().reindex(range(24)).values


def spectra(df):
    full = df.reindex(pd.date_range(df.index[0], df.index[-1], freq="h"))
    L, out, n, i = 240, {c: 0 for c in df}, 0, 0
    win = np.hanning(L)
    while i + L <= len(full):
        seg = full.iloc[i:i + L]
        if seg.isna().any(axis=1).mean() < 0.05:
            seg = seg.interpolate(limit_direction="both")
            for c in df:
                x = seg[c].values - seg[c].values.mean()
                out[c] = out[c] + 2 * np.abs(np.fft.rfft(x * win)) ** 2 / (win ** 2).sum()
            n += 1
            i += L // 2
        else:
            i += 24
    if n < 3:
        return None
    f = np.fft.rfftfreq(L, 1.0)[1:]
    edges = np.unique(np.round(np.geomspace(1, len(f), 26)).astype(int))
    mid, res = [], {c: [] for c in df}
    for a, b in zip(edges[:-1], edges[1:]):
        sl = slice(a - 1, b - 1)
        mid.append(f[sl].mean())
        for c in df:
            res[c].append(float((f[sl] * (out[c] / n)[1:][sl]).mean()))
    return dict(segments=n, period_h=[1 / x for x in mid], fS=res)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    for name in ("repo", "data", "series", "out"):
        ap.add_argument(f"--{name}", type=Path, required=True)
    a = ap.parse_args()
    sys.path.insert(0, str(a.repo / "src"))
    from mpas_meqbr import era5, obs, vertical
    from mpas_meqbr.config import load_config
    cfg = load_config()
    boa = load("boa", a.repo / "scripts/06_report/build_obs_availability.py")

    ds = xr.concat([xr.load_dataset(p) for p in sorted(a.series.glob("part_*.nc"))], dim="time",
                   data_vars="minimal", coords="minimal", compat="override").sortby("time")
    t = pd.DatetimeIndex(ds.time.values)
    months = sorted(set(t.strftime("%Y-%m")))
    ym = t.strftime("%Y-%m").values
    cells = pd.read_csv(a.series / "site_cells.csv", dtype={"site": str}).set_index("site")
    stations = {s["id"]: s for s in cfg.surface["stations"]}

    files = [a.data / f"data/era5/era5_wind_{y}.nc" for y in (2021, 2022)]
    files += sorted((a.data / "data/era5").glob("era5_wind_????-??.nc"))
    era = xr.concat([era5._standardise(xr.open_dataset(p))[["u10", "v10", "u100", "v100"]] for p in files],
                    dim="time").sortby("time").load()
    era_hours = era.indexes["time"].intersection(t)
    era_months = pd.Series(1, era_hours.strftime("%Y-%m")).groupby(level=0).sum()
    era_ok = [m for m in months if era_months.get(m, 0) == (ym == m).sum()]

    def era_site(lat, lon):
        return era5.at_point(era, lat, lon).set_index("time").reindex(t)

    def model(site, h):
        s = ds.sel(site=site)
        if h == 10:
            u, v = s.u10.values, s.v10.values
        else:
            k = vertical.match_heights(s.height_agl.values, [h], cfg.height_tolerance_m)[h][0]
            u, v = s.uReconstructZonal.values[:, k], s.uReconstructMeridional.values[:, k]
        return np.hypot(u, v), (270 - np.rad2deg(np.arctan2(v, u))) % 360

    out = dict(generated_utc=pd.Timestamp.now("UTC").strftime("%Y-%m-%dT%H:%MZ"), months=months,
               era5_months=era_ok, era5_missing=[m for m in months if m not in era_ok],
               scales_h=SCALES, speed_classes=CLASSES, sites={}, validation={})

    # ---------------- exploration: EXP03 (and ERA5) at every site, all hours ----
    for site in ds.site.values:
        s = ds.sel(site=site)
        c = cells.loc[site]
        v100, d100 = model(site, 100)
        v150, _ = model(site, 150)
        v10, _ = model(site, 10)
        e = era_site(c.site_lat, c.site_lon)
        lh = (t + pd.Timedelta(hours=-3)).hour
        rec = dict(lat=c.site_lat, lon=c.site_lon, surface=c.surface, distance_km=c.distance_km,
                   name=stations[site]["name"] if site in stations else site,
                   kind=stations[site]["kind"] if site in stations else "perfilador" if site != "ANM" else "plataforma",
                   monthly={}, month_hour=[], roses={}, profile={}, surface_cycle={}, season={})
        g = pd.DataFrame(dict(v=v100, v10=v10, wpd=0.5 * RHO * v100 ** 3, cf100=power(v100), cf150=power(v150),
                              era=e.speed_100.values, era_wpd=0.5 * RHO * e.speed_100.values ** 3,
                              era_cf=power(e.speed_100.values),
                              sst=s.sst.values - 273.15, t2m=s.t2m.values - 273.15, hpbl=s.hpbl.values,
                              hfx=s.hfx.values, lh=s.lh.values)).groupby(ym)
        mm = g.mean()
        for col in mm:
            vals = mm[col].where(mm.index.isin(era_ok)) if col.startswith("era") else mm[col]
            rec["monthly"][col] = vals.reindex(months).values
        rec["monthly"]["p10"] = g.v.quantile(.1).reindex(months).values
        rec["monthly"]["p90"] = g.v.quantile(.9).reindex(months).values
        mh = pd.Series(v100).groupby([ym, lh]).mean().unstack().reindex(months)
        rec["month_hour"] = mh.values
        z = s.height_agl.values
        for sn, mo in {"ano": list(range(1, 13)), **SEASONS}.items():
            k = np.isin(t.month, mo)
            rec["roses"][sn] = rose(v100[k], d100[k])
            sp = np.hypot(s.uReconstructZonal.values, s.uReconstructMeridional.values)[k]
            rec["profile"][sn] = dict(z=z, v=sp.mean(0), day=sp[(lh[k] >= 10) & (lh[k] <= 16)].mean(0),
                                      night=sp[(lh[k] >= 22) | (lh[k] <= 4)].mean(0))
            rec["surface_cycle"][sn] = {n: by_hour(t[k], x[k]) for n, x in (
                ("hpbl", s.hpbl.values), ("hfx", s.hfx.values), ("lh", s.lh.values),
                ("dT", s.sst.values - s.t2m.values))}
            dd = dist(v100[k])
            dd["cf150"] = float(power(v150[k]).mean())
            rec["season"][sn] = dd
        out["sites"][site] = r(rec)

    # ---------------- observations ------------------------------------------------
    obsdir = a.data / "data/obs"
    O = {}
    for key, name in (("P0", "P0_LiDAR"), ("LPI", "LPI_LiDAR")):
        st = cfg.site(key)
        h = obs.observed_at_model_heights(obs.to_hourly(obs.read_lidar(st, a.data), min_samples=4), st.height_map)
        O[name] = (key, st.lat, st.lon, 100, {int(k): x.set_index("time") for k, x in h.groupby("model_height")})
    sodar = obsdir / "EOSOLAR_P1_Maranhao_LIDAR_SODAR/P1_SODAR.mat"
    from scipy.io import loadmat
    sd = loadmat(str(sodar), simplify_cells=True)["SD"]
    tidy = boa.read_sodar_tidy(sodar).drop(columns="direction")
    fr = []
    for i, lev in enumerate(np.asarray(sd["levels"], float)):
        tt = pd.DatetimeIndex(pd.Timestamp("1970-01-01") + pd.to_timedelta(
            np.asarray(sd["mtime"], float)[i] - obs.MATLAB_EPOCH_OFFSET, unit="D")).round("min") + pd.Timedelta(hours=obs.EOSOLAR_TO_UTC_H)
        fr.append(pd.DataFrame(dict(time=tt, height=lev, direction=np.asarray(sd["dir"], float)[i])))
    dd = pd.concat(fr).drop_duplicates(["time", "height"])
    dd.loc[~dd.direction.between(0, 360), "direction"] = np.nan
    tidy = tidy.merge(dd, on=["time", "height"], how="left")
    h = obs.observed_at_model_heights(obs.to_hourly(tidy, min_samples=4), {k: [k] for k in (50, 100, 150, 200)})
    O["P1_SODAR"] = ("P0", -2.724877, -42.575182, 100,
                     {int(k): x.set_index("time") for k, x in h.groupby("model_height")})
    for sid, st in stations.items():
        ff = [p for y in (2021, 2022, 2023) if (p := a.data / f"data/stations/isd_{sid}_{y}.csv").exists()]
        w = obs.parse_isd_wind(pd.concat([pd.read_csv(f, dtype=str, usecols=["DATE", "WND"]) for f in ff]))
        O[f"ISD_{sid}"] = (sid, st["lat"], st["lon"], 10, {10: w.set_index("time")})

    for name, (key, lat, lon, h0, ob) in O.items():
        e = era_site(lat, lon)
        vm, dm = model(key, h0)
        o = ob[h0].reindex(t)
        df = pd.DataFrame(dict(obs=o.speed.values, EXP03=vm, ERA5=e[f"speed_{h0}"].values,
                               d_obs=o.direction.values, d_EXP03=dm, d_ERA5=e[f"dir_{h0}"].values), t)
        two, three = df[df.obs.notna()], df[df.obs.notna() & df.ERA5.notna()]
        V = dict(site=key, height=h0, lat=lat, lon=lon, n=len(two), n_common=len(three),
                 months=sorted(set(two.index.strftime("%Y-%m"))),
                 months_common=sorted(set(three.index.strftime("%Y-%m"))))
        # monthly means on paired hours
        V["monthly"] = {}
        for smp, d in (("exp03", two), ("common", three)):
            gg = d.groupby(d.index.strftime("%Y-%m"))
            keep = gg.size()[gg.size() >= 72].index
            V["monthly"][smp] = dict(
                months=list(keep), n=[int(gg.size()[m]) for m in keep],
                **{c: gg[c].mean()[keep].values for c in ("obs", "EXP03", "ERA5")},
                stats={c: [err(d[c2].obs.values, d[c2][c].values) for c2 in
                           (d.index.strftime("%Y-%m") == m for m in keep)]
                       for c in (("EXP03", "ERA5") if smp == "common" else ("EXP03",))},
                cf={c: [float(power(d[c][d.index.strftime("%Y-%m") == m]).mean()) for m in keep]
                    for c in (("obs", "EXP03", "ERA5") if smp == "common" else ("obs", "EXP03"))})
        # distributions, roses
        V["dist"] = {"exp03": {c: dist(two[c].values) for c in ("obs", "EXP03")}}
        if len(three) >= 200:
            V["dist"]["common"] = {c: dist(three[c].values) for c in ("obs", "EXP03", "ERA5")}
        for smp in V["dist"].values():
            for c in list(smp):
                if c != "obs":
                    smp[c]["overlap"] = float(np.minimum(smp[c]["hist"], smp["obs"]["hist"]).sum())
        V["roses"] = {c: rose(three[c].values, three["d_" + c].values) for c in ("obs", "EXP03", "ERA5")} \
            if len(three) >= 200 else {}
        # direction error
        V["direction"] = {}
        for c in ("EXP03", "ERA5"):
            x = three[(three.obs >= 4) & three.d_obs.notna()]
            if len(x) >= 200:
                dif = (x["d_" + c] - x.d_obs + 180) % 360 - 180
                V["direction"][c] = dict(n=len(x), bias=np.rad2deg(np.angle(np.exp(1j * np.deg2rad(dif)).mean())),
                                         mae=dif.abs().mean())
        # hodographs (anomaly of the mean diurnal cycle of u, v)
        V["hodograph"] = {}
        for sn, mo in {"ano": list(range(1, 13)), **SEASONS}.items():
            x = three[np.isin(three.index.month, mo) & three.d_obs.notna()]
            hh = (x.index + pd.Timedelta(hours=-3)).hour
            if len(x) < 240 or len(set(hh)) < 24:
                continue
            H = {}
            for c in ("obs", "EXP03", "ERA5"):
                th = np.deg2rad(x["d_" + c].values)
                u = by_hour(x.index, -x[c].values * np.sin(th))
                v = by_hour(x.index, -x[c].values * np.cos(th))
                H[c] = dict(u=u - u.mean(), v=v - v.mean(), um=u.mean(), vm=v.mean())
            V["hodograph"][sn] = dict(n=len(x), **H)
        # skill by averaging scale
        V["scale"] = {}
        for w in SCALES:
            b = (t - t[0]).total_seconds().values // 3600 // w
            x = df[["obs", "EXP03", "ERA5"]].where(df.obs.notna() & df.ERA5.notna())
            gb = x.groupby(b)
            m = gb.mean()[gb.obs.count() >= 0.8 * w].dropna()
            if len(m) >= 12:
                V["scale"][w] = {c: err(m.obs.values, m[c].values) for c in ("EXP03", "ERA5")}
        # leave-one-month-out bias correction
        mo = three.index.strftime("%Y-%m").values
        full = [m for m in sorted(set(mo)) if (mo == m).sum() >= 72]
        if len(full) >= 3:
            V["rival"] = dict(months=full)
            x = three[np.isin(mo, full)]
            mx = x.index.strftime("%Y-%m").values
            for c in ("EXP03", "ERA5"):
                cor = x[c].values.copy()
                for m in full:
                    oth = mx != m
                    cor[mx == m] *= x.obs.values[oth].mean() / x[c].values[oth].mean()
                V["rival"][c] = dict(raw=err(x.obs.values, x[c].values), corrected=err(x.obs.values, cor))
        sp = spectra(three[["obs", "EXP03", "ERA5"]]) if len(three) > 800 else None
        V["spectrum"] = sp
        # vertical profiles and shear (profilers): hours with all four levels
        if h0 == 100:
            P = pd.DataFrame({h: x.speed for h, x in ob.items() if h <= 200}).reindex(t).dropna()
            V["profile"] = {}
            M = pd.DataFrame({h: model(key, h)[0] for h in P.columns}, t).loc[P.index]
            for sn, mo_ in {"ano": list(range(1, 13)), **SEASONS}.items():
                k = np.isin(P.index.month, mo_)
                if k.sum() < 240:
                    continue
                al = lambda q: np.log(q[150].mean() / q[50].mean()) / np.log(3)
                hh = (P.index[k] + pd.Timedelta(hours=-3)).hour
                V["profile"][sn] = dict(n=int(k.sum()), z=list(P.columns), obs=P[k].mean().values,
                                        EXP03=M[k].mean().values, alpha_obs=al(P[k]), alpha_EXP03=al(M[k]),
                                        alpha_h_obs=[al(P[k][hh == i]) for i in range(24)],
                                        alpha_h_EXP03=[al(M[k][hh == i]) for i in range(24)])
        out["validation"][name] = r(V)

    a.out.write_text(json.dumps(r(out), separators=(",", ":"), allow_nan=False))
    print(a.out, a.out.stat().st_size, "bytes; ERA5 months", len(era_ok), "of", len(months))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
