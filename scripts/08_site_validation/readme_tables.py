#!/usr/bin/env python
"""MEQ-07.1 — fill the tables of the results README from the CSV files.

Replaces the text between ``<!-- tabela:NAME -->`` and ``<!-- fim:NAME -->``, so no
number in the tables is typed by hand.

    python readme_tables.py results/site_validation/meq07_1 [--print]
"""
import re
import sys
from pathlib import Path

import pandas as pd

D = Path(sys.argv[1])
SITES = {"P0_LiDAR": "P0 LiDAR", "LPI_LiDAR": "Porto-Ilha", "P1_SODAR": "P1 SODAR"}
GROUPS = {"selecao": "seleção", "independentes": "independentes", "DJF": "DJF", "MAM": "MAM",
          "JJA": "JJA", "SON": "SON"}
s = pd.read_csv(D / "scores.csv")
s["instrument"] = pd.Categorical(s.instrument, s.instrument.unique(), ordered=True)
s["group"] = pd.Categorical(s.group, ["todos", "selecao", "independentes", "fora_nov2021", "nov2021",
                                      "out2022", "DJF", "MAM", "JJA", "SON"], ordered=True)
m = pd.read_csv(D / "diurnal_metrics.csv")
curves = pd.read_csv(D / "diurnal_curves.csv")


def f(x, nd=2, sign=False):
    if pd.isna(x):
        return "–"
    t = f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}"
    if float(t) == 0:
        t = t.replace("-", "").replace("+", "")
    return t.replace(".", ",").replace("-", "−")


def months(txt):
    """'2022-06 2022-07 2022-12' -> 'jun–jul/22, dez/22'."""
    names = "jan fev mar abr mai jun jul ago set out nov dez".split()
    p = pd.PeriodIndex(txt.split(), freq="M")
    runs = [[p[0], p[0]]]
    for q in p[1:]:
        if q == runs[-1][1] + 1 and q.year == runs[-1][0].year:
            runs[-1][1] = q
        else:
            runs.append([q, q])
    return ", ".join((names[a.month - 1] + ("" if a == b else "–" + names[b.month - 1]) + f"/{a.year % 100}")
                     for a, b in runs)


def table(head, rows):
    al = ["---" if i < 2 else "---:" for i in range(len(head))]
    return "\n".join("| " + " | ".join(r) + " |" for r in [head, al, *rows])


def paired(df):
    """One row per site, group and height with EXP03 and ERA5 side by side."""
    key = ["instrument", "group", "height_m"]
    x = df[df.source == "EXP03"].set_index(key)
    e = df[df.source == "ERA5"].set_index(key)
    j = x.join(e, rsuffix="_e", how="inner").sort_index().reset_index()
    return j


def duo(r, c, nd=2, sign=False):
    return f"{f(r[c], nd, sign)} / {f(r[c + '_e'], nd, sign)}"


def scores(df, name, with_months):
    rows = []
    for _, r in paired(df).iterrows():
        sk = f"{f(r.skill_vs_era5)} [{f(r.skill_vs_era5_lo)}; {f(r.skill_vs_era5_hi)}]"
        rows.append([name(r), GROUPS[r.group]] + ([months(r.months)] if with_months else []) + [
            str(r.n), f(r.obs_mean), duo(r, "model_mean"), duo(r, "bias", 2, True), duo(r, "rmse"),
            duo(r, "crmse"), duo(r, "r"), duo(r, "std_ratio"), duo(r, "wpd_rel_bias_pct", 0, True),
            f"{f(r.p90_obs, 1)} / {f(r.p90_model, 1)} / {f(r.p90_model_e, 1)}", sk])
    head = ["Sítio", "Grupo"] + (["Meses"] if with_months else []) + [
        "n", "Média obs", "Média EXP03 / ERA5", "Viés", "RMSE", "RMSE sem viés", "r", "σmod/σobs",
        "Viés WPD (%)", "p90 obs / EXP03 / ERA5", "Skill [IC 95 %]"]
    return table(head, rows)


def all_hours():
    d = s[(s["sample"] == "exp03_todas_horas") & (s.kind == "profiler") & (s.height_m == 100)
          & s.group.isin(GROUPS)].sort_values(["instrument", "group"])
    rows = [[SITES[r.instrument], GROUPS[r.group], months(r.months), str(r.n), f(r.obs_mean), f(r.model_mean),
             f(r.bias, 2, True), f(r.rmse), f(r.crmse), f(r.r), f(r.std_ratio), f(r.wpd_rel_bias_pct, 0, True),
             f"{f(r.p90_obs, 1)} / {f(r.p90_model, 1)}"] for _, r in d.iterrows()]
    return table(["Sítio", "Grupo", "Meses", "n", "Média obs", "Média EXP03", "Viés", "RMSE", "RMSE sem viés",
                  "r", "σmod/σobs", "Viés WPD (%)", "p90 obs / EXP03"], rows)


def monthly():
    p = D / "scores_monthly.csv"
    if not p.exists():
        return "_Ainda não calculado._"
    d = pd.read_csv(p)
    rows = []
    for _, r in paired(d[d.height_m == 100]).iterrows():
        rows.append([SITES[r.instrument], r.months, str(r.n), f(r.obs_mean), duo(r, "bias", 2, True),
                     duo(r, "rmse"), duo(r, "crmse"), duo(r, "r"), duo(r, "std_ratio"),
                     duo(r, "wpd_rel_bias_pct", 0, True),
                     f"{f(r.p90_obs, 1)} / {f(r.p90_model, 1)} / {f(r.p90_model_e, 1)}",
                     f"{f(r.skill_vs_era5)} [{f(r.skill_vs_era5_lo)}; {f(r.skill_vs_era5_hi)}]"])
    return table(["Sítio", "Mês", "n", "Média obs", "Viés", "RMSE", "RMSE sem viés", "r", "σmod/σobs",
                  "Viés WPD (%)", "p90 obs / EXP03 / ERA5", "Skill [IC 95 %]"], rows)


def shape_rmse(inst, g, h, src):
    """RMSE between mean diurnal curves after removing the daily mean of each one."""
    c = curves[(curves.instrument == inst) & (curves.group == g) & (curves.height_m == h)
               & (curves["sample"] == "comum_era5")]
    d = (c[src] - c[src].mean()) - (c.obs - c.obs.mean())
    return float((d ** 2).mean() ** 0.5)


def diurnal(kind_profiler, groups):
    h = 100 if kind_profiler else 10
    d = m[(m["sample"] == "comum_era5") & m.group.isin(groups)
          & ((m.kind == "profiler") == kind_profiler) & (m.height_m == h)]
    rows = []
    for inst in d.instrument.unique():
        for g in groups:
            q = d[(d.instrument == inst) & (d.group == g)].set_index("source")
            if not {"obs", "EXP03", "ERA5"} <= set(q.index):
                continue
            o, x, e = q.loc["obs"], q.loc["EXP03"], q.loc["ERA5"]
            rows.append([SITES.get(inst, o.label), GROUPS[g], str(int(o.n)),
                         f"{f(o.amplitude)} / {f(x.amplitude)} / {f(e.amplitude)}",
                         f"{int(o.peak_hour)} / {int(x.peak_hour)} / {int(e.peak_hour)}",
                         f"{f(x.curve_r)} / {f(e.curve_r)}",
                         f"{f(shape_rmse(inst, g, h, 'EXP03'))} / {f(shape_rmse(inst, g, h, 'ERA5'))}"])
    return table(["Sítio", "Grupo", "n", "Amplitude obs / EXP03 / ERA5 (m/s)",
                  "Hora do máximo obs / EXP03 / ERA5", "r da curva EXP03 / ERA5",
                  "RMSE da curva sem a média EXP03 / ERA5 (m/s)"], rows)


def sensitivity():
    """Profiler skill with the reference intervals and with whole-day resampling."""
    b = pd.read_csv(D / "scores_day_bootstrap.csv").set_index(["instrument", "group", "height_m", "source"])
    verdict = lambda lo, hi: "EXP03 melhor" if lo > 0 else "ERA5 melhor" if hi < 0 else "sem diferença detectável"
    rows = []
    for _, r in paired(prof).iterrows():
        q = b.loc[(r.instrument, r.group, r.height_m, "EXP03")]
        ic = lambda a, c: f"{f(a[c])} [{f(a[c + '_lo'])}; {f(a[c + '_hi'])}]"
        rows.append([SITES[r.instrument], GROUPS[r.group], ic(r, "skill_vs_era5"), ic(q, "skill_vs_era5"),
                     verdict(q.skill_vs_era5_lo, q.skill_vs_era5_hi), ic(q, "skill_centred"),
                     verdict(q.skill_centred_lo, q.skill_centred_hi)])
    return table(["Sítio", "Grupo", "Skill, IC da MEQ-04", "Skill, IC por dias inteiros", "Leitura",
                  "Skill sem viés, IC por dias inteiros", "Leitura sem viés"], rows)


def p1_cycle():
    """P1 diurnal cycle by height, every EXP03 hour, with intervals of the amplitude and phase errors."""
    names = {"nov2021": "nov/2021", "fora_nov2021": "fora de nov/2021", "independentes": "independentes", "DJF": "DJF",
             "MAM": "MAM", "JJA": "JJA", "SON": "SON (set/2022)"}
    d = m[(m.instrument == "P1_SODAR") & (m["sample"] == "exp03_todas_horas")].set_index(["group", "height_m", "source"])
    rows = []
    for g, n in names.items():
        for h in (50, 100, 150, 200):
            o, x = d.loc[(g, h, "obs")], d.loc[(g, h, "EXP03")]
            rows.append([n, str(h), f"{f(o.amplitude)} / {f(x.amplitude)}", f"{f(x.amp_error)} [{f(x.amp_error_lo)}; {f(x.amp_error_hi)}]",
                         f"{int(o.peak_hour)} / {int(x.peak_hour)}", f"{f(x.phase_error_h, 0)} [{f(x.phase_error_lo, 0)}; {f(x.phase_error_hi, 0)}]", f(x.curve_r)])
    return table(["Grupo", "Altura (m)", "Amplitude obs / EXP03 (m/s)", "Erro de amplitude [IC 95 %]",
                  "Hora do máximo obs / EXP03 (local)", "Erro de fase (h) [IC 95 %]", "r da curva"], rows)


common = s[(s["sample"] == "comum_era5") & s.group.isin(GROUPS)]
prof = common[(common.kind == "profiler") & (common.height_m == 100)]
stat = common[common.kind != "profiler"]
label = stat.drop_duplicates("instrument").set_index("instrument").label.to_dict()
TABLES = {
    "perfiladores_comum": lambda: scores(prof, lambda r: SITES[r.instrument], True),
    "perfiladores_todas": all_hours,
    "mensal": monthly,
    "sensibilidade_ic": sensitivity,
    "estacoes_comum": lambda: scores(stat, lambda r: label[r.instrument], False),
    "diurno_perfiladores": lambda: diurnal(True, ["independentes", "DJF", "MAM", "JJA", "SON"]),
    "ciclo_p1": p1_cycle,
    "diurno_estacoes": lambda: diurnal(False, ["independentes", "DJF", "MAM", "JJA", "SON"]),
}
if "--print" in sys.argv:
    for k, fn in TABLES.items():
        print(f"## {k}\n{fn()}\n")
    raise SystemExit
readme = D / "README.md"
txt = readme.read_text()
for k, fn in TABLES.items():
    pat = re.compile(rf"(<!-- tabela:{k} -->\n).*?(<!-- fim:{k} -->)", re.S)
    txt, n = pat.subn(lambda mo: mo.group(1) + "\n" + fn() + "\n\n" + mo.group(2), txt)
    assert n == 1, f"marker for {k} found {n} times"
readme.write_text(txt)
