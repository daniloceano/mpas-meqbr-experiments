#!/usr/bin/env python
"""Build the MEQ-07 evaluation page (results/report/meq07_avaliacao.html).

Reads only consolidated tables already in the repository plus the production
monitor snapshot (branch ``monitor``). It never opens model history or hourly
observations, so it can be rebuilt at any time, including while the simulation
or the ERA5 download is running. Panels whose inputs do not exist yet are drawn
as "pending" and fill themselves in on the next build.

    python scripts/06_report/build_meq07_dashboard.py
"""
from __future__ import annotations

import csv
import io
import json
import math
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from jinja2 import Environment, FileSystemLoader, StrictUndefined

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from mpas_meqbr import sci_colormaps  # noqa: E402
from mpas_meqbr.plotting import EXPERIMENT_COLORS  # noqa: E402

SV = ROOT / "results/site_validation/meq07_1"
DG = ROOT / "results/site_validation/meq07_dashboard/site_diagnostics.json"
TPL = ROOT / "docs/templates/meq07_dashboard"
RM = ROOT / "results/resource_maps/meq07_2"
LAYERS = "assets/interactive/meq07_2"
OUT = ROOT / "results/report/meq07_avaliacao.html"
BBOX = (-46.5, -33.5, -7.5, 1.0)          # lon0, lon1, lat0, lat1


def clean(x):
    if isinstance(x, float):
        return None if not math.isfinite(x) else round(x, 4)
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [clean(v) for v in x]
    return x


def scores():
    """Scores of MEQ-07.1. In the hours shared with ERA5 the intervals come from whole-day
    resampling (scores_day_bootstrap.csv): the MEQ-04 routine skips hours near data gaps."""
    s = pd.read_csv(SV / "scores.csv")
    key = ["instrument", "group", "height_m", "source"]
    b = pd.read_csv(SV / "scores_day_bootstrap.csv").set_index(key)
    k = s["sample"] == "comum_era5"
    ci = [c for c in s.columns if c.endswith(("_lo", "_hi"))]
    s.loc[k, ci] = b.loc[pd.MultiIndex.from_frame(s.loc[k, key]), ci].values
    return s


def rows_of(d):
    return clean(d.round(4).astype(object).where(d.notna(), None).to_dict("records"))


def rows(path, drop=()):
    if not isinstance(path, pd.DataFrame) and not path.exists():
        return []
    d = (path if isinstance(path, pd.DataFrame) else pd.read_csv(path)).drop(columns=list(drop), errors="ignore")
    return {"cols": list(d.columns), "rows": clean(d.astype(object).where(d.notna(), None).values.tolist())}


def monitor():
    def show(name):
        for ref in ("origin/monitor", "monitor"):
            p = subprocess.run(["git", "show", f"{ref}:{name}"], cwd=ROOT, capture_output=True, text=True)
            if p.returncode == 0:
                return p.stdout
        return None
    s = show("status.json")
    if s is None:
        return None
    s = json.loads(s)
    keep = ("generated_utc", "sim_now", "sim_days", "rate_24h", "rate_6h", "rate_mean", "lbc_slack_days",
            "used_prod_tb", "disk_free_tb", "n_restarts", "last_restart", "decisions", "legs")
    st = {k: s.get(k) for k in keep}
    st["alerts"] = [{"code": a["code"], "msg": a["msg"]} for a in s.get("alerts", [])]
    h = list(csv.DictReader(io.StringIO(show("status_history.csv") or "")))
    st["history"] = [[r["generated_utc"], float(r["rate_24h"]) if r["rate_24h"] else None] for r in h]
    return st


def geography():
    g = json.loads((ROOT / "results/interactive/geo/geography.json").read_text())["layers"]
    lon0, lon1, lat0, lat1 = BBOX
    out = {}
    for name in ("land", "coastline", "states"):
        paths = []
        for f in g[name]["features"]:
            geo = f["geometry"]
            c = geo["coordinates"]
            parts = {"LineString": [c], "MultiLineString": c, "Polygon": c,
                     "MultiPolygon": [r for p in c for r in p]}[geo["type"]]
            for p in parts:
                if any(lon0 - 1 <= x[0] <= lon1 + 1 and lat0 - 1 <= x[1] <= lat1 + 1 for x in p):
                    # clamp far vertices: keeps polygons closed and the file small
                    q = [[round(min(max(x[0], lon0 - 2), lon1 + 2), 2),
                          round(min(max(x[1], lat0 - 2), lat1 + 2), 2)] for x in p]
                    paths.append([v for i, v in enumerate(q) if i == 0 or v != q[i - 1]])
        out[name] = paths
    return out


def maps():
    """MEQ-07.2 production maps (annual and seasonal, balanced by calendar month)."""
    m = json.loads((RM / "layers.json").read_text())
    res = {}
    for e in m["entries"]:
        if not (ROOT / "results/report" / LAYERS / e["file"]).exists():
            raise SystemExit(f"layer {e['file']} missing: run scripts/09_resource_maps/fetch_results.sh")
        res[f"{e['variable']}|{e['period']}|{e['source']}"] = dict(
            src=f"{LAYERS}/{e['file']}", **{k: e[k] for k in ("vmin", "vmax", "unit", "label", "extent", "stops")})
    return res


def representativity():
    """Cell-by-cell scores around P0/P1 and the local geometry of the mesh."""
    c = pd.read_csv(RM / "cell_scores.csv")
    c = c[c.instrument.isin(["P1_SODAR", "P0_LiDAR"]) & (c.height_m == 100)]
    y = pd.read_csv(RM / "cell_cycles.csv")
    y = y[y.instrument.isin(["P1_SODAR", "P0_LiDAR"]) & (y.height_m == 100)]
    cyc = {f"{i}|{g}|{s}|{k}": clean(d.sort_values("local_hour").speed.round(3).tolist())
           for (i, g, s, k), d in y.groupby(["instrument", "group", "source", "cell"])}
    h = pd.read_csv(RM / "cell_shear.csv")
    shear = {f"{i}|{s}|{k}": clean(d.sort_values("local_hour").alpha.round(3).tolist())
             for (i, s, k), d in h.groupby(["instrument", "source", "cell"])}
    k = pd.read_csv(RM / "clock_lags.csv")
    k = {i: clean(k[k.pair == f"pressão {i} × EXP03"][["lag_h", "r"]].round(3).values.T.tolist()) for i in ("P0_LiDAR", "P1_LiDAR")}
    return dict(clock=k, scores=rows_of(c), cycles=cyc, shear=shear, geometry=json.loads((RM / "local_geometry.json").read_text()))


def climatology():
    d = pd.read_csv(ROOT / "results/tables/era5_climatology_sites.csv")
    d = d[d.year <= 2020]                 # keep the simulated months out of their own reference
    g = d.groupby(["site", "month"]).mean_speed_100
    q = pd.DataFrame(dict(mean=g.mean(), p10=g.quantile(.1), p90=g.quantile(.9), lo=g.min(), hi=g.max()))
    years = f"{d.year.min()}–{d.year.max()}"
    return {"years": years, **{s: clean(q.loc[s].values.tolist()) for s in ("P0", "LPI")}}


def availability():
    d = pd.read_csv(ROOT / "results/obs_availability/availability_monthly.csv")
    d = d[(d.month >= "2021-11") & (d.month <= "2023-11")]
    inst = pd.read_csv(ROOT / "results/obs_availability/instruments.csv").set_index("instrument")
    out = []
    for name, g in d.groupby("instrument", sort=False):
        out.append(dict(id=name, label=str(inst.label.get(name, name)), kind=str(inst.kind.get(name, "")),
                        pct=dict(zip(g.month, clean((100 * g.valid_hours / g.hours_in_month).tolist())))))
    return out


def br(v, d=2, sign=False):
    if v is None or not math.isfinite(v):
        return "—"
    s = f"{v:+.{d}f}" if sign else f"{v:.{d}f}"
    if float(s) == 0:
        s = s.lstrip("+-")
    return s.replace("-", "−").replace(".", ",")


MES = "jan fev mar abr mai jun jul ago set out nov dez".split()


def span(months):
    """['2022-09','2022-10','2022-11'] -> 'set–nov/22'; gaps are listed."""
    idx = [int(m[:4]) * 12 + int(m[5:]) - 1 for m in months]
    runs = []
    for i in idx:
        if runs and i == runs[-1][1] + 1:
            runs[-1][1] = i
        else:
            runs.append([i, i])

    def lab(i, year=True):
        return MES[i % 12] + (f"/{i // 12 % 100:02d}" if year else "")
    return " e ".join(lab(a) if a == b else f"{lab(a, a // 12 != b // 12)}–{lab(b)}" for a, b in runs)


def era_note(diag):
    """Visible warning above every three-way comparison while ERA5 months are missing."""
    if not diag["era5_missing"]:
        return ""
    V = diag["validation"]
    return ('<p class="partial"><b>ERA5 parcial</b> (%d de %d meses). A comparação com o ERA5 usa só: Porto-Ilha, %s; '
            'P1, %s; P0, %s. Falta a estação chuvosa em Porto-Ilha.</p>' % (
                len(diag["era5_months"]), len(diag["months"]),
                *(span(V[k]["months_common"]) for k in ("LPI_LiDAR", "P1_SODAR", "P0_LiDAR"))))


def facts(diag):
    """Every number quoted in the prose, computed from the same tables as the charts."""
    s = scores()
    c = pd.read_csv(SV / "diurnal_metrics.csv")

    def sc(inst, group, source, sample="comum_era5", h=100):
        q = s[(s.instrument == inst) & (s.group == group) & (s.source == source)
              & (s["sample"] == sample) & (s.height_m == h)]
        return q.iloc[0]

    def cy(inst, group, source, sample="exp03_todas_horas", h=100):
        q = c[(c.instrument == inst) & (c.group == group) & (c.source == source)
              & (c["sample"] == sample) & (c.height_m == h)]
        return q.iloc[0]
    V = diag["validation"]
    L = V["LPI_LiDAR"]
    sp = L["spectrum"]
    short = [i for i, p in enumerate(sp["period_h"]) if p <= 4]
    share = {k: sum(sp["fS"][k][i] for i in short) / sum(sp["fS"]["obs"][i] for i in short) for k in ("EXP03", "ERA5")}
    F = dict(
        lpi_x=sc("LPI_LiDAR", "todos", "EXP03"), lpi_e=sc("LPI_LiDAR", "todos", "ERA5"),
        lpi_ind=sc("LPI_LiDAR", "independentes", "EXP03"),
        p1_x=sc("P1_SODAR", "fora_nov2021", "EXP03"), p1_e=sc("P1_SODAR", "fora_nov2021", "ERA5"),
        p0_x=sc("P0_LiDAR", "todos", "EXP03"), p0_e=sc("P0_LiDAR", "todos", "ERA5"),
        cyc_p1_o=cy("P1_SODAR", "fora_nov2021", "obs"), cyc_p1_x=cy("P1_SODAR", "fora_nov2021", "EXP03"),
        cyc_lpi_o=cy("LPI_LiDAR", "independentes", "obs"), cyc_lpi_x=cy("LPI_LiDAR", "independentes", "EXP03"),
        cyc_lpi_e=cy("LPI_LiDAR", "independentes", "ERA5", "comum_era5"),
        cyc_p1_e=cy("P1_SODAR", "fora_nov2021", "ERA5", "comum_era5"),
        season={i: [(g, sc(i, g, "EXP03"), sc(i, g, "ERA5")) for g in ("DJF", "MAM", "JJA", "SON")]
                for i in ("LPI_LiDAR", "P1_SODAR")},
        rivals={k: V[k]["rival"] for k in ("LPI_LiDAR", "P1_SODAR")},
        prof={k: V[k]["profile"]["ano"] for k in ("P0_LiDAR", "P1_SODAR", "LPI_LiDAR")},
        dist=L["dist"]["common"], rival=L.get("rival"), share=share, direction={k: V[k]["direction"] for k in V},
        n_era=len(diag["era5_months"]), n_months=len(diag["months"]), missing=diag["era5_missing"])
    k = pd.read_csv(RM / "cell_scores.csv")
    k = k[k.height_m == 100].sort_values("distance_km")
    h = pd.read_csv(RM / "cell_shear.csv")

    def cell(inst, group, kind):
        q = k[(k.instrument == inst) & (k.group == group)]
        return (q[q.reference] if kind == "usada" else q[q.source == "ERA5"] if kind == "ERA5" else q[q.kind == kind]).iloc[0]

    def night(inst, c, hours=(20, 21, 22, 23, 0, 1, 2, 3, 4, 5)):
        return h[(h.instrument == inst) & (h.cell == c) & h.local_hour.isin(hours)].alpha.mean()
    u, l = cell("P1_SODAR", "independentes", "usada"), cell("P1_SODAR", "independentes", "terra")
    F["k1"] = dict(u=u, l=l, e=cell("P1_SODAR", "independentes", "ERA5"), djf=cell("P1_SODAR", "DJF", "terra"),
                   lid_u=cell("P1_LiDAR", "todos", "usada"), lid_l=cell("P1_LiDAR", "todos", "terra"), p0_l=cell("P0_LiDAR", "independentes", "terra"),
                   a_obs=night("P1_SODAR", -1), a_u=night("P1_SODAR", u.cell), a_l=night("P1_SODAR", l.cell))
    b = pd.read_csv(RM / "sea_band_statistics.csv")
    F["band"] = {(p, c): q.iloc[0] for (p, c), q in b[b.sector.str.startswith("Toda")].groupby(["period", "band_km"])}
    q = b[(b.period == "ano") & (b.band_km == "20–50")].sort_values("wpd_exp03")
    F["sec"] = dict(hi=q.iloc[-1], lo=q.iloc[0])
    F["coast"] = pd.read_csv(RM / "mask_effect_coast.csv").groupby(["km_to_sea", "group"]).first().loc["0–8"]
    F["mask"] = pd.read_csv(RM / "mask_summary.csv").set_index("item").value
    t = pd.read_csv(RM / "cells_turned_into_sea.csv")
    F["fict_box"] = int((t.lon.between(*BBOX[:2]) & t.lat.between(*BBOX[2:])).sum())
    st = s[(s.kind != "profiler") & (s["sample"] == "comum_era5") & (s.group == "independentes")
           & (s.source == "EXP03") & s.skill_vs_era5.notna()]
    F["st_better"] = int((st.skill_vs_era5_lo > 0).sum())
    F["st_worse"] = int((st.skill_vs_era5_hi < 0).sum())
    F["st_total"] = len(st)
    bias = s[(s.kind != "profiler") & (s["sample"] == "exp03_todas_horas") & (s.group == "todos")
             & (s.source == "EXP03") & (s.height_m == 10)].bias
    F["st_lo"], F["st_hi"] = bias.min(), bias.max()
    F["lpi_months"] = span(L["months_common"])
    F["span"] = lambda txt: span(txt.split())
    F["verdict"] = lambda q, k: ("EXP03" if q[k + "_lo"] > 0 else "ERA5" if q[k + "_hi"] < 0 else "")
    return F


def main() -> int:
    diag = json.loads(DG.read_text())
    mon = monitor()
    keep_cols = ("label",)
    data = dict(
        scores=rows(scores()), monthly=rows(SV / "scores_monthly.csv"),
        cyc=rows(SV / "diurnal_metrics.csv", keep_cols), curves=rows(SV / "diurnal_curves.csv"),
        diag=diag, monitor=mon, clim=climatology(), avail=availability(), geo=geography(), maps=maps(), rep=representativity(),
        bands=rows_of(pd.read_csv(RM / "sea_band_statistics.csv")),
        bbox=BBOX, colors={k: EXPERIMENT_COLORS[k] for k in ("OBS", "EXP03", "ERA5")},
        pal={k: [x["colour"] for x in sci_colormaps.stops(k, 24)] for k in ("batlow", "vik", "lipari")})
    env = Environment(loader=FileSystemLoader(TPL), undefined=StrictUndefined, autoescape=False)
    env.filters["br"] = br
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    html = env.get_template("page.html.j2").render(
        css=(ROOT / "docs/templates/report_v2/report.css").read_text() + (TPL / "page.css").read_text(),
        js=(TPL / "page.js").read_text(), F=facts(diag), era_note=era_note(diag), diag=diag, mon=mon, commit=commit,
        built=datetime.now(timezone.utc).strftime("%d/%m/%Y %H:%M UTC"),
        refs=json.loads((TPL / "references.json").read_text()),
        data=json.dumps(clean(data), separators=(",", ":"), ensure_ascii=False, allow_nan=False).replace("</", "<\\/"))
    OUT.write_text(html)
    print(OUT.relative_to(ROOT), f"{OUT.stat().st_size / 1e6:.2f} MB; ERA5 {len(diag['era5_months'])}/{len(diag['months'])} months")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
