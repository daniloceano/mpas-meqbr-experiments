#!/usr/bin/env python
"""Rows that must not change when ERA5 months are added (MEQ-07.1).

Compares every ``exp03_todas_horas`` row and every selection-group row
(selecao, nov2021, out2022) of the new tables with the reference ones, and the
files that do not depend on ERA5 byte for byte. Exit 1 on any difference.

    python regression_check.py <reference dir> <new dir>
"""
import hashlib
import sys
from pathlib import Path

import pandas as pd

ref, new = map(Path, sys.argv[1:3])
bad = 0
for name in ("scores.csv", "diurnal_metrics.csv", "diurnal_curves.csv"):
    a, b = (pd.read_csv(d / name, dtype=str, keep_default_na=False) for d in (ref, new))
    pick = lambda t: t[(t["sample"] == "exp03_todas_horas")
                       | t["group"].isin(["selecao", "nov2021", "out2022"])].reset_index(drop=True)
    a, b = pick(a), pick(b)
    same = a.equals(b)
    bad += not same
    print(f"{name}: {len(a)} reference rows, {len(b)} new rows, identical={same}")
for name in ("anm_scores.csv", "anm_diurnal_metrics.csv", "check_nov2021_vs_60x90.csv",
             "exp03_site_series.csv.gz", "exp03_level_heights.csv", "exp03_hours_per_month.csv"):
    same = len({hashlib.md5((d / name).read_bytes()).hexdigest() for d in (ref, new)}) == 1
    bad += not same
    print(f"{name}: identical={same}")
raise SystemExit(1 if bad else 0)
