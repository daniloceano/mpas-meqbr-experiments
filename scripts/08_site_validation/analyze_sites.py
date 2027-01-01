#!/usr/bin/env python
"""MEQ-07.1 — EXP03 × ERA5 × observations at the sites, by month group and season.

Same QC and ``obs.to_hourly`` as MEQ-04 (DEC-MEQ-004 limitation applies).
ERA5 is read from the two period files (2021, 2022) plus the monthly files
``era5_wind_AAAA-MM.nc`` (they must not overlap in time). At profilers it is compared at 100 m only, at ISD stations at
10 m. Confidence intervals: moving 24 h blocks that never cross data gaps,
2000 resamples, same draws for both sources.

    python analyze_sites.py --repo <code> --data <checkout with data/> \
        --series <dir with part_*.nc> --out <new dir>

Observed hourly series are never written; only statistics and mean cycles.
"""
from __future__ import annotations

import argparse, hashlib, importlib.util, json, sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

SEED, BLOCK, NBOOT = 20260902, 24, 2000
SELECTION = ["2021-11", "2022-10"]
SEASONS = {"DJF": [12, 1, 2], "MAM": [3, 4, 5], "JJA": [6, 7, 8], "SON": [9, 10, 11]}
HEIGHTS = [50, 100, 150, 200, 250]
TZ = -3


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def groups(t: pd.DatetimeIndex) -> dict:
    ym = t.strftime("%Y-%m")
    sel = ym.isin(SELECTION)
    g = {"todos": np.ones(len(t), bool), "selecao": sel, "independentes": ~sel,
         "fora_nov2021": ym != "2021-11", "nov2021": ym == "2021-11", "out2022": ym == "2022-10"}
    for k, months in SEASONS.items():      # seasons use independent months only
        g[k] = ~sel & t.month.isin(months)
    return {k: np.asarray(v) for k, v in g.items()}


def stats(o, m):
    e = m - o
    bias = e.mean(-1)
    mse = (e ** 2).mean(-1)
    so, sm = o.std(-1), m.std(-1)
    cov = ((o - o.mean(-1, keepdims=True)) * (m - m.mean(-1, keepdims=True))).mean(-1)
    wo, wm = (o ** 3).mean(-1), (m ** 3).mean(-1)
    return dict(bias=bias, rmse=np.sqrt(mse), crmse=np.sqrt(np.maximum(mse - bias ** 2, 0)),
                r=cov / (so * sm), std_ratio=sm / so, wpd_rel_bias_pct=100 * (wm - wo) / wo,
                mse=mse, cmse=np.maximum(mse - bias ** 2, 0))


def score(t, obs, models: dict, metrics) -> list[dict]:
    """One row per source; skill columns for EXP03 when ERA5 is among the sources."""
    n = len(t)
    if n < 3 * BLOCK:
        return [dict(source=k, n=n) for k in models]
    rng = np.random.default_rng(SEED)
    cand = metrics._contiguous_block_indices(t, BLOCK)
    idx = np.stack([metrics._gap_aware_resample_indices(t, BLOCK, rng, cand) for _ in range(NBOOT)])
    point = {k: stats(obs, m) for k, m in models.items()}
    boot = {k: {} for k in models}
    for chunk in np.array_split(np.arange(NBOOT), 20):
        o = obs[idx[chunk]]
        for k, m in models.items():
            for name, v in stats(o, m[idx[chunk]]).items():
                boot[k].setdefault(name, []).append(v)
    boot = {k: {n_: np.concatenate(v) for n_, v in d.items()} for k, d in boot.items()}
    ci = lambda v: np.percentile(v, [2.5, 97.5])
    rows = []
    for k, m in models.items():
        row = dict(source=k, n=n, obs_mean=obs.mean(), model_mean=m.mean(),
                   obs_wpd=0.5 * metrics.AIR_DENSITY * np.mean(obs ** 3),
                   model_wpd=0.5 * metrics.AIR_DENSITY * np.mean(m ** 3),
                   p90_obs=np.percentile(obs, 90), p90_model=np.percentile(m, 90))
        for name in ("bias", "rmse", "crmse", "r", "std_ratio", "wpd_rel_bias_pct"):
            row[name] = point[k][name]
            row[name + "_lo"], row[name + "_hi"] = ci(boot[k][name])
        if k == "EXP03" and "ERA5" in models:
            for name, key in (("skill_vs_era5", "mse"), ("skill_centred", "cmse")):
                row[name] = 1 - point[k][key] / point["ERA5"][key]
                row[name + "_lo"], row[name + "_hi"] = ci(1 - boot[k][key] / boot["ERA5"][key])
        rows.append(row)
    return rows


def peaks(curve, frac=0.2):
    """Number of circular local maxima with prominence >= frac of the range."""
    from scipy.signal import find_peaks
    c = np.concatenate([curve, curve, curve])
    p, _ = find_peaks(c, prominence=frac * (curve.max() - curve.min()))
    return int(((p >= 24) & (p < 48)).sum())


def harmonic(curve):
    z = (curve * np.exp(-2j * np.pi * np.arange(24) / 24)).sum() / 12
    return abs(z) * 2, (-np.angle(z) * 24 / (2 * np.pi)) % 24      # peak-to-trough, peak hour


def diurnal(t, series: dict):
    """Curves (local hour) and amplitude/phase with a day-resampling interval."""
    local = t + pd.Timedelta(hours=TZ)
    hour = local.hour.values
    day = pd.factorize(local.normalize())[0]
    nd = day.max() + 1
    cnt = np.zeros((nd, 24))
    np.add.at(cnt, (day, hour), 1)
    if (cnt.sum(0) < 10).any():
        return None, []
    sums = {}
    for k, v in series.items():
        s = np.zeros((nd, 24))
        np.add.at(s, (day, hour), v)
        sums[k] = s
    curves = {k: s.sum(0) / cnt.sum(0) for k, s in sums.items()}
    rng = np.random.default_rng(SEED)
    draws = rng.integers(0, nd, size=(NBOOT, nd))
    w = np.stack([np.bincount(d, minlength=nd) for d in draws]).astype(float)
    den = w @ cnt
    den[den == 0] = np.nan
    boot = {k: (w @ s) / den for k, s in sums.items()}
    rows = []
    obs = curves["obs"]
    for k in series:
        c = curves[k]
        a1, p1 = harmonic(c)
        row = dict(source=k, n=len(t), min_n_hour=int(cnt.sum(0).min()), amplitude=np.ptp(c),
                   peak_hour=int(c.argmax()), min_hour=int(c.argmin()), n_peaks=peaks(c),
                   h1_amplitude=a1, h1_peak_hour=p1, mean=c.mean())
        row["amplitude_lo"], row["amplitude_hi"] = np.nanpercentile(np.ptp(boot[k], axis=1), [2.5, 97.5])
        if k != "obs":
            wrap = lambda d: (d + 12) % 24 - 12
            row["amp_error"] = np.ptp(c) - np.ptp(obs)
            row["amp_error_lo"], row["amp_error_hi"] = np.nanpercentile(
                np.ptp(boot[k], axis=1) - np.ptp(boot["obs"], axis=1), [2.5, 97.5])
            row["phase_error_h"] = wrap(int(c.argmax()) - int(obs.argmax()))
            pe = wrap(np.argmax(boot[k], 1) - np.argmax(boot["obs"], 1))
            row["phase_error_lo"], row["phase_error_hi"] = np.percentile(pe, [2.5, 97.5])
            row["h1_phase_error_h"] = wrap(p1 - harmonic(obs)[1])
            row["curve_rmse"] = np.sqrt(np.mean((c - obs) ** 2))
            row["curve_r"] = np.corrcoef(c, obs)[0, 1]
        rows.append(row)
    return curves, rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    for name in ("repo", "data", "series", "out"):
        ap.add_argument(f"--{name}", type=Path, required=True)
    a = ap.parse_args()
    sys.path.insert(0, str(a.repo / "src"))
    from mpas_meqbr import era5, metrics, obs, pairing, vertical
    from mpas_meqbr.config import load_config
    cfg = load_config()
    a.out.mkdir(parents=True, exist_ok=True)

    parts = sorted(a.series.glob("part_*.nc"))
    ds = xr.concat([xr.load_dataset(p) for p in parts], dim="time", data_vars="minimal",
                   coords="minimal", compat="override").sortby("time")
    times = pd.DatetimeIndex(ds.time.values)
    assert times.equals(pd.date_range("2021-11-01", "2023-06-30 23:00", freq="h")), "incomplete series"
    cells = pd.read_csv(a.series / "site_cells.csv", dtype={"site": str}).set_index("site")

    def model(site, height):
        s = ds.sel(site=site)
        if height == 10:
            return pd.Series(np.hypot(s.u10.values, s.v10.values), times)
        k, _ = vertical.match_heights(s.height_agl.values, [height], cfg.height_tolerance_m)[height]
        return pd.Series(np.hypot(s.uReconstructZonal.values[:, k],
                                  s.uReconstructMeridional.values[:, k]), times)

    era_files = [a.data / "data/era5" / f"era5_wind_{y}.nc" for y in (2021, 2022)]
    era_files += sorted((a.data / "data/era5").glob("era5_wind_????-??.nc"))
    era = xr.concat([era5._standardise(xr.open_dataset(p)) for p in era_files], dim="time").load()
    assert not era.indexes["time"].duplicated().any(), "overlapping ERA5 files"
    era = era.sortby("time")
    missing = times.difference(era.indexes["time"])
    assert missing.empty, f"ERA5 lacks {len(missing)} hours, first {missing[:1]}"

    def era_at(lat, lon):
        d = era5.at_point(era, lat, lon).set_index("time")
        return {10: d.speed_10, 100: d.speed_100}

    # ---- observations, hourly, on model heights -------------------------
    sys.path.insert(0, str(a.repo / "scripts/06_report"))
    spec = importlib.util.spec_from_file_location("boa", a.repo / "scripts/06_report/build_obs_availability.py")
    boa = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(boa)
    obsdir = a.data / "data/obs"
    inputs = []
    observed = {}                      # name -> (site cell key, lat, lon, {height: Series})

    def by_height(tidy, hmap):
        h = obs.observed_at_model_heights(obs.to_hourly(tidy, min_samples=4), hmap)
        return {int(k): g.set_index("time").speed for k, g in h.groupby("model_height")}

    for key, name in (("P0", "P0_LiDAR"), ("LPI", "LPI_LiDAR")):
        site = cfg.site(key)
        inputs.append(a.data / site.source_file)
        observed[name] = (key, site.lat, site.lon, by_height(obs.read_lidar(site, a.data), site.height_map))
    sodar = obsdir / "EOSOLAR_P1_Maranhao_LIDAR_SODAR/P1_SODAR.mat"
    inputs.append(sodar)
    observed["P1_SODAR"] = ("P0", -2.724877, -42.575182,
                            by_height(boa.read_sodar_tidy(sodar), {h: [h] for h in HEIGHTS}))
    stations = {}
    for st in cfg.surface["stations"]:
        stations[st["id"]] = st
    for sid, st in stations.items():
        files = [a.data / f"data/stations/isd_{sid}_{y}.csv" for y in (2021, 2022, 2023)]
        files = [f for f in files if f.exists()]
        inputs += files
        df = pd.concat([pd.read_csv(f, dtype=str, usecols=["DATE", "WND"]) for f in files])
        w = obs.parse_isd_wind(df).set_index("time").speed
        observed[f"ISD_{sid}"] = (sid, st["lat"], st["lon"], {10: w})

    scores, cyc, curves_out, months = [], [], [], []
    for name, (key, lat, lon, ob) in observed.items():
        e5 = era_at(lat, lon)
        kind = "station" if name.startswith("ISD_") else "profiler"
        label = stations[key]["name"] if kind == "station" else name
        skind = stations[key]["kind"] if kind == "station" else kind
        for h, series in ob.items():
            base = pd.DataFrame({"obs": series, "EXP03": model(key, h)}).dropna()
            if h in e5:
                base = base.join(e5[h].rename("ERA5"))
            gr = groups(base.index)
            samples = {"exp03_todas_horas": (["EXP03"], np.ones(len(base), bool))}
            if "ERA5" in base:
                samples["comum_era5"] = (["EXP03", "ERA5"], base.ERA5.notna().values)
            for sample, (srcs, keep) in samples.items():
                for g, mask in gr.items():
                    d = base[mask & keep]
                    if d.empty:
                        continue
                    head = dict(instrument=name, label=label, kind=skind, group=g, height_m=h, sample=sample,
                                months=" ".join(sorted(set(d.index.strftime("%Y-%m")))))
                    for r in score(d.index, d.obs.values, {s: d[s].values for s in srcs}, metrics):
                        scores.append(head | r)
                    if h == 250:
                        continue
                    curves, rows = diurnal(d.index, {c: d[c].values for c in ["obs", *srcs]})
                    if curves is None:
                        continue
                    cyc += [head | r for r in rows]
                    for i in range(24):
                        curves_out.append({k: head[k] for k in ("instrument", "group", "height_m", "sample")}
                                          | {"local_hour": i} | {c: curves[c][i] for c in curves})
            # month by month diurnal cycle (profilers)
            if kind == "profiler" and h != 250:
                for ym, d in base.groupby(base.index.strftime("%Y-%m")):
                    curves, rows = diurnal(d.index, {"obs": d.obs.values, "EXP03": d.EXP03.values})
                    if curves is not None:
                        cyc += [dict(instrument=name, label=label, kind=skind, group=f"mes_{ym}",
                                     height_m=h, sample="exp03_todas_horas", months=ym) | r for r in rows]
            for ym, d in base.groupby(base.index.strftime("%Y-%m")):
                months.append(dict(instrument=name, height_m=h, month=ym, obs_exp03_hours=len(d),
                                   obs_exp03_era5_hours=int(d.ERA5.notna().sum()) if "ERA5" in d else 0))

    fmt = dict(index=False, float_format="%.4f")
    pd.DataFrame(scores).to_csv(a.out / "scores.csv", **fmt)
    pd.DataFrame(cyc).to_csv(a.out / "diurnal_metrics.csv", **fmt)
    pd.DataFrame(curves_out).to_csv(a.out / "diurnal_curves.csv", **fmt)
    pd.DataFrame(months).to_csv(a.out / "hours_per_month.csv", **fmt)

    # ---- ANM-1/PPE1A, apart: unknown height and time zone (UTC assumed) ----
    anm = obsdir / "WIND_DATA_ANM_1_PPE1A_20250819100158.csv"
    inputs.append(anm)
    raw = pd.read_csv(anm, sep=";", dtype=str)
    spd = pd.to_numeric(raw.METE_VL_WSPD.str.replace(",", "."), errors="coerce")
    ok = (raw.FLG_BRT_WSPD == "1") & (raw.FLG_OP_WSPD == "0") & spd.between(0, 40)
    s = pd.Series(spd[ok].values, pd.to_datetime(raw.DT_ACQUISITION[ok], format="%d/%m/%Y %H:%M").values)
    s = s.groupby(level=0).mean()
    rows, crows = [], []
    for h in (10, 50, 100, 150):
        base = pd.DataFrame({"obs": s, "EXP03": model("ANM", h)}).dropna()
        for g, mask in groups(base.index).items():
            d = base[mask]
            if d.empty:
                continue
            head = dict(instrument="ANM", group=g, model_height_m=h)
            rows += [head | r for r in score(d.index, d.obs.values, {"EXP03": d.EXP03.values}, metrics)]
            curves, cr = diurnal(d.index, {"obs": d.obs.values, "EXP03": d.EXP03.values})
            if curves is not None:
                crows += [head | r for r in cr]
    pd.DataFrame(rows).to_csv(a.out / "anm_scores.csv", **fmt)
    pd.DataFrame(crows).to_csv(a.out / "anm_diurnal_metrics.csv", **fmt)

    # ---- check nov/2021 at P0 against the 60x90 verification -------------
    ref = pd.read_csv(a.repo / "results/provenance/MEQ-06/block2/check_60x90/c3_scores_2021.csv")
    ref = ref[ref.experiment == "EXP03_90p"].set_index("height_m")
    chk = []
    for h in (50, 100, 150, 200):
        d = pd.DataFrame({"obs": observed["P0_LiDAR"][3][h], "m": model("P0", h)}).dropna()
        d = d.loc["2021-11-01":"2021-12-01 00:00"]
        b = metrics.basic_scores(d.obs, d.m)
        chk.append(dict(height_m=h, n=b["n"], n_c3=ref.n[h], bias=b["bias"], bias_c3=ref.bias[h],
                        rmse=b["rmse"], rmse_c3=ref.rmse[h], r=b["r"], r_c3=ref.r[h]))
    pd.DataFrame(chk).to_csv(a.out / "check_nov2021_vs_60x90.csv", **fmt)
    print(pd.DataFrame(chk).round(4).to_string(index=False))

    # ---- EXP03 hourly series at the sites (model output, publishable) -----
    frames = []
    for site in ds.site.values:
        x = ds.sel(site=site)
        d = {"time": times, "site": site}
        for k in range(ds.sizes["level"]):
            z = float(x.height_agl.values[k])
            d[f"u_z{k}"] = x.uReconstructZonal.values[:, k]
            d[f"v_z{k}"] = x.uReconstructMeridional.values[:, k]
        for v in ("u10", "v10", "t2m", "hpbl", "hfx", "lh", "sst"):
            d[v] = x[v].values
        frames.append(pd.DataFrame(d))
    pd.concat(frames).to_csv(a.out / "exp03_site_series.csv.gz", index=False, float_format="%.3f",
                             compression={"method": "gzip", "mtime": 0})
    lv = pd.DataFrame([dict(site=s, level=f"z{k}", height_agl_m=round(float(ds.height_agl.sel(site=s)[k]), 2))
                       for s in ds.site.values for k in range(ds.sizes["level"])])
    lv.to_csv(a.out / "exp03_level_heights.csv", index=False)
    cells.reset_index().to_csv(a.out / "site_cells.csv", index=False)
    pd.concat([pd.read_csv(p.with_suffix(".files.csv")) for p in parts]).sort_values("file").to_csv(
        a.out / "history_files_read.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    pd.DataFrame({"month": times.strftime("%Y-%m")}).value_counts().sort_index().rename("exp03_hours") \
        .reset_index().to_csv(a.out / "exp03_hours_per_month.csv", index=False)
    prov = dict(inputs={str(p): md5(p) for p in inputs + era_files},
                outputs={p.name: md5(p) for p in sorted(a.out.iterdir()) if p.name != "provenance.json"},
                extraction=[json.loads(p.read_text()) for p in sorted(a.series.glob("summary_*.json"))],
                note="history files are listed with size and mtime; no MD5 of them (would need reading whole files)")
    (a.out / "provenance.json").write_text(json.dumps(prov, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
