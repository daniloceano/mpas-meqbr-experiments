#!/usr/bin/env python
"""MEQ-06.10 C3 — 60- and 90-rank EXP03 against LiDAR with the MEQ-03 method (rank_experiments.py):
same extraction, pairing on common hours, 24-h block bootstrap and gap-aware paired test.
The repository is only read; a scratch root (symlinks + the extracted 90-rank files) is used.
    python c3_metrics.py <repo> <prod_run_dir> <out_dir>
"""
import sys, importlib.util, itertools
from dataclasses import replace
from pathlib import Path
import numpy as np, pandas as pd
REPO, RUN, OUT = map(Path, sys.argv[1:4]); ROOT = OUT / "meq03_root"; ST = ROOT / "results/site_timeseries"; ST.mkdir(parents=True, exist_ok=True)
if not (ROOT / "data").exists(): (ROOT / "data").symlink_to(REPO / "data")
for f in (REPO / "results/site_timeseries").iterdir():
    if not (ST / f.name).exists(): (ST / f.name).symlink_to(f)
sys.path.insert(0, str(REPO / "src"))
from mpas_meqbr import metrics, pairing
from mpas_meqbr.config import load_config
spec = importlib.util.spec_from_file_location("ext", REPO / "scripts/01_extract/extract_site_timeseries.py")
ext = importlib.util.module_from_spec(spec); spec.loader.exec_module(ext); ext.REPO_ROOT = ROOT
cfg = load_config()
class Shim:
    def path(self, *a): return ROOT.joinpath(*a)
P90 = "EXP03_90p"; EXPS = [*cfg.experiment_keys, P90]
period = sys.argv[4]
leg = replace(cfg.leg("EXP03", period), experiment=P90, history_dir=RUN)
ext.extract_leg(leg, cfg.site(leg.validation_site), Shim(), n_cells=5, force=False)
fr = pairing.load_paired(cfg, EXPS, period, common=True, repo_root=ROOT)
rm = lambda o, m: float(np.sqrt(np.mean((m - o) ** 2)))
S, T = [], []
for h in (50, 100, 150, 200):
    sub = {e: d[d.model_height == h].sort_values("time") for e, d in fr.items()}
    for e, d in sub.items():
        s = metrics.basic_scores(d.obs_speed, d.mod_speed); c = metrics.block_bootstrap_ci(d.obs_speed.values, d.mod_speed.values, rm, block_hours=24, n_boot=2000)
        S.append(dict(experiment=e, period=period, site=leg.validation_site, height_m=h, n=s["n"], bias=s["bias"], rmse=s["rmse"], rmse_lo=c["lo"], rmse_hi=c["hi"], r=s["r"]))
    for ref, e in [("EXP03", P90)] + [(x, y) for x in sub for y in ("EXP03", P90) if x not in ("EXP03", P90)]:
        m = sub[ref].merge(sub[e][["time", "mod_speed"]], on="time", suffixes=("_a", "_b"))
        t = metrics.gap_aware_paired_skill_test(m.time, m.obs_speed, m.mod_speed_a, m.mod_speed_b, block_hours=24, n_boot=2000)
        T.append(dict(period=period, height_m=h, a=ref, b=e, n=t["n"], rmse_a=t["rmse_reference"], rmse_b=t["rmse_model"], gain_rmse_b=t["rmse_reference"] - t["rmse_model"], delta_mse=t["delta_mse"], lo=t["lo"], hi=t["hi"], significant=t["significant"]))
pd.DataFrame(S).to_csv(OUT / f"c3_scores_{period}.csv", index=False, float_format="%.4f"); pd.DataFrame(T).to_csv(OUT / f"c3_paired_{period}.csv", index=False, float_format="%.4f")
pd.set_option("display.width", 200); print(pd.DataFrame(S).round(3).to_string(index=False)); print(pd.DataFrame(T).round(3).to_string(index=False))
