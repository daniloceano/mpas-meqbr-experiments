#!/usr/bin/env python
"""MEQ-07.2 — in which time zone are the P0 and P1 files? Checks that need no metadata.

1. Semidiurnal pressure tide: near the equator its maxima fall close to 10 h and
   22 h local solar time. The LiDARs carry a barometer and a thermometer.
   Control: INMET/airport stations nearby, whose UTC clock is known (NOAA ISD).
2. Lag between the LiDAR barometer and the surface pressure of EXP03 (UTC).
3. Lag between the P1 SODAR (no barometer) and the P0 LiDAR, 4 km apart.
4. Lag between 100 m winds and ERA5/EXP03; control: Porto-Ilha (UTC known).

    python clock_audit.py --repo <code> --data <checkout> --run <prod/run> --series <MEQ-07.1 series> --out <new dir>
Writes statistics only.
"""
from __future__ import annotations

import argparse, importlib.util, sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr
from netCDF4 import Dataset

LON = {"P0_LiDAR": -42.5548, "P1_LiDAR": -42.5752}
FMT = "history.%Y-%m-%d_%H.%M.%S.nc"


def tide(p: pd.Series):
    """Phase (hour of the first maximum, in the clock of the index) and amplitude of the 12 h tide."""
    p = p.resample("h").mean().interpolate(limit=3)
    p = (p - p.rolling(24, center=True, min_periods=20).mean()).dropna()
    g = p.groupby(p.index.hour).mean().reindex(range(24)).interpolate(limit_direction="both")
    z = (g.values * np.exp(-2j * np.pi * 2 * np.arange(24) / 24)).sum() / 12
    return (-np.angle(z) * 12 / (2 * np.pi)) % 12, abs(z), len(p)


def lag_r(x: pd.Series, y: pd.Series, step_min: int, span_h: float):
    out = []
    for k in np.arange(-span_h * 60, span_h * 60 + 1, step_min):
        s = x.copy(); s.index = s.index + pd.Timedelta(minutes=float(k))
        c = pd.concat([s, y], axis=1).dropna()
        out.append((k / 60, c.iloc[:, 0].corr(c.iloc[:, 1]), len(c)))
    return pd.DataFrame(out, columns=["lag_h", "r", "n"])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    for n in ("repo", "data", "run", "series", "out"):
        ap.add_argument(f"--{n}", type=Path, required=True)
    a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    sys.path[:0] = [str(a.repo / "src"), str(a.repo / "scripts/06_report")]
    from scipy.io import loadmat
    from mpas_meqbr import era5, obs
    obs.EOSOLAR_TO_UTC_H = 0                      # this script needs the file clock as it is
    from mpas_meqbr.config import load_config
    spec = importlib.util.spec_from_file_location("boa", a.repo / "scripts/06_report/build_obs_availability.py")
    boa = importlib.util.module_from_spec(spec); spec.loader.exec_module(boa)
    O = a.data / "data/obs"; EO = O / "EOSOLAR_P1_Maranhao_LIDAR_SODAR"
    LF = {"P0_LiDAR": O / "P0_LIDAR_matrix.mat", "P1_LiDAR": EO / "P1_LIDAR_matrix.mat"}
    stamp = lambda m: (pd.Timestamp("1970-01-01") + pd.to_timedelta(np.asarray(m, float) - 719529, unit="D")).round("min")
    rows, lags, press = [], [], {}
    for n, f in LF.items():
        L = loadmat(str(f), simplify_cells=True)["L"]
        d = pd.DataFrame({k: np.asarray(L[k], float) for k in ("press", "temp")}, index=stamp(L["mtime"]))
        d = d[d.press.between(900, 1100) & (d.temp > 5)]; press[n] = d.press
        ph, amp, nh = tide(d.press); T = d.temp.groupby(d.index.hour).mean()
        rows.append(dict(source=n, clock="desconhecido", hours=nh, tide_max_file_h=ph, tide_amp_hPa=amp, solar_h_if_utc=(ph + LON[n] / 15) % 12,
                         solar_h_if_local=(ph + 3 + LON[n] / 15) % 12, t_max_file_h=int(T.idxmax()), t_min_file_h=int(T.idxmin())))
    for st in load_config().surface["stations"]:
        fs = [p for y in (2021, 2022) if (p := a.data / f"data/stations/isd_{st['id']}_{y}.csv").exists()]
        if not fs:
            continue
        d = pd.concat([pd.read_csv(p, dtype=str, usecols=lambda c: c in ("DATE", "SLP", "MA1", "TMP")) for p in fs])
        t = pd.DatetimeIndex(pd.to_datetime(d.DATE)).round("h")
        p = pd.Series(np.nan, t)
        for col, item in (("SLP", 0), ("MA1", 2), ("MA1", 0)):
            if col in d and p.notna().sum() < 1000:
                v = pd.to_numeric(d[col].str.split(",").str[item], errors="coerce"); p = pd.Series(np.where(v < 11000, v / 10, np.nan), t)
        T = pd.to_numeric(d.TMP.str.split(",").str[0], errors="coerce").to_numpy(); T = pd.Series(np.where(T < 900, T / 10, np.nan), t)
        p = p[p.between(900, 1100)]; p = p[~p.index.duplicated()]
        full = p.groupby(p.index.hour).size().reindex(range(24), fill_value=0).min() > 60
        if not full:
            continue
        ph, amp, nh = tide(p); g = T.groupby(T.index.hour).mean()
        rows.append(dict(source=f"ISD {st['name']}", clock="UTC conhecido", hours=nh, tide_max_file_h=ph, tide_amp_hPa=amp, solar_h_if_utc=(ph + st["lon"] / 15) % 12,
                         solar_h_if_local=(ph + 3 + st["lon"] / 15) % 12, t_max_file_h=int(g.idxmax()), t_min_file_h=int(g.idxmin())))

    site = pd.read_csv(a.series / "site_cells.csv", dtype={"site": str}).set_index("site")
    cell = int(site.cell["P0"])
    times = pd.date_range("2021-10-21 01:00", "2021-11-11 00:00", freq="h")
    sp = []
    for t in times:
        f = a.run / t.strftime(FMT)
        if f.exists():
            with Dataset(f) as d:
                sp.append((t, float(d["surface_pressure"][0, cell]) / 100))
    sp = pd.Series(dict(sp)); ph, amp, nh = tide(sp)
    rows.append(dict(source="EXP03, célula do P0", clock="UTC conhecido", hours=nh, tide_max_file_h=ph, tide_amp_hPa=amp,
                     solar_h_if_utc=(ph - 42.55 / 15) % 12, solar_h_if_local=(ph + 3 - 42.55 / 15) % 12))
    sp10 = sp.resample("10min").interpolate()
    for n, p in press.items():
        p = p.resample("10min").mean().interpolate(limit=2); lags.append(lag_r(p, sp10, 30, 6).assign(pair=f"pressão {n} × EXP03"))

    hourly = lambda d, h: obs.to_hourly(d[d.height == h]).set_index("time").speed
    p0, so, p1 = obs.read_p0_lidar(LF["P0_LiDAR"]), boa.read_sodar_tidy(EO / "P1_SODAR.mat"), obs.read_p0_lidar(LF["P1_LiDAR"])
    raw = lambda d: d[d.height == 100].drop_duplicates("time").set_index("time").speed.resample("10min").mean()
    hf = lambda s: s - s.rolling(73, center=True, min_periods=40).mean()      # keep variations shorter than 12 h
    lags.append(lag_r(hf(raw(so)), hf(raw(p0)), 10, 5).assign(pair="vento P1_SODAR × P0_LiDAR (<12 h)"))
    lags.append(lag_r(raw(so), raw(p0), 10, 5).assign(pair="vento P1_SODAR × P0_LiDAR"))

    # 5. Turbulence after sunrise erases the nocturnal shear: daily cycle of alpha (50-150 m) in the file clock.
    sh = []
    for n, d, seas in (("P1_SODAR", so, True), ("P0_LiDAR", p0, False), ("P1_LiDAR", p1, False)):
        w = d[d.height.isin([50, 150])].drop_duplicates(["time", "height"]).pivot(index="time", columns="height", values="speed").dropna()
        w = w[(w > 3).all(axis=1)]
        al = np.log(w[150] / w[50]) / np.log(3); q = al.index.year * 10 + (al.index.month - 1) // 3 + 1
        for k, v in (al.groupby(q) if seas else [("all", al)]):
            c = v.groupby(v.index.hour + v.index.minute / 60).median().rolling(5, center=True, min_periods=1).mean()
            if len(c) < 140:
                continue
            hi, lo = c.quantile(.9), c.quantile(.1); mid = (hi + lo) / 2; day = c[(c.index > 3) & (c.index < 16)]
            drop = next((t for t in day.index if day[t] < mid and (day[t:].iloc[:6] < mid).all()), np.nan)
            sh.append(dict(source=n, quarter=str(k), n=len(v), alpha_p90=hi, alpha_p10=lo, shear_drop_file_h=drop))
    pd.DataFrame(sh).to_csv(a.out / "clock_shear.csv", index=False, float_format="%.3f"); print(pd.DataFrame(sh).round(2).to_string(index=False))

    ds = xr.concat([xr.open_dataset(f) for f in sorted(a.series.glob("part_*.nc"))], dim="time", data_vars="minimal", coords="minimal", compat="override")
    fs = [a.data / f"data/era5/era5_wind_{y}.nc" for y in (2021, 2022)] + sorted((a.data / "data/era5").glob("era5_wind_????-??.nc"))
    e = xr.concat([era5._standardise(xr.open_dataset(f)) for f in fs], dim="time").sortby("time")
    lpi = obs.read_lidar(load_config().site("LPI"), a.data)
    for n, s, la, lo, c in (("P1_SODAR", hourly(so, 100), -2.724877, -42.575182, "P0"), ("P0_LiDAR", hourly(p0, 100), -2.694107, -42.554807, "P0"),
                            ("P1_LiDAR", hourly(p1, 100), -2.724877, -42.575182, "P0"), ("LPI_LiDAR", hourly(lpi, 100), -4.8789425, -37.1478801, "LPI")):
        q = era5.at_point(e, la, lo).set_index("time").speed_100
        x = ds.sel(site=c); k = int(np.argmin(abs(x.height_agl.values - 100)))
        m = pd.Series(np.hypot(x.uReconstructZonal.values[:, k], x.uReconstructMeridional.values[:, k]), pd.DatetimeIndex(x.time.values))
        for nm, y in (("ERA5", q), ("EXP03", m)):
            lags.append(lag_r(s, y, 60, 6).assign(pair=f"vento {n} × {nm}"))
    R = pd.DataFrame(rows); G = pd.concat(lags)
    R.to_csv(a.out / "clock_tide.csv", index=False, float_format="%.2f"); G.to_csv(a.out / "clock_lags.csv", index=False, float_format="%.4f")
    print(R.round(2).to_string(index=False))
    b = G.sort_values("r").groupby("pair", sort=False).tail(1)
    print(b.round(3).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
