#!/usr/bin/env python
"""MEQ-07.2 — compare the files prepared for the corrected-mask test with the production's.

control x production init.nc : does the 1-process chain reproduce the 60-process one?
test x control init.nc       : what changes, and in how many cells besides the recovered ones?
test x production sfc_update : same, for the daily SST.
Writes one CSV and prints a summary. Read only.

    python check_inputs.py --test-dir T --production P --mesh M --out inputs_check.csv
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from netCDF4 import Dataset


def compare(a: Path, b: Path, cells, label):
    rows = []
    with Dataset(a) as x, Dataset(b) as y:
        x.set_auto_mask(False); y.set_auto_mask(False)
        nt = min(len(x.dimensions["Time"]), len(y.dimensions["Time"])) if "Time" in x.dimensions else None
        for v in x.variables:
            if v not in y.variables:
                rows.append(dict(pair=label, field=v, note="missing in the second file")); continue
            if x[v].dtype == "S1":
                continue
            d = x[v].dimensions
            p, q = ((x[v][:nt], y[v][:nt]) if d and d[0] == "Time" else (x[v][...], y[v][...]))
            diff = (p != q) & ~((p != p) & (q != q))      # NaN in both files is not a difference (q2)
            if not diff.any():
                continue
            r = dict(pair=label, field=v, max_abs=float(np.nanmax(np.abs(p.astype("f8") - q))), max_field=float(np.nanmax(np.abs(q))))
            if "nCells" in d:
                m = np.moveaxis(diff, d.index("nCells"), 0).reshape(diff.shape[d.index("nCells")], -1).any(1)
                r.update(cells=int(m.sum()), cells_outside_recovered=int(m.sum() - m[cells].sum()))
            rows.append(r)
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    for n in ("test-dir", "production", "out"):
        ap.add_argument(f"--{n}", type=Path, required=True)
    ap.add_argument("--mesh", required=True)
    a = ap.parse_args()
    t, p, m = a.test_dir, a.production / "preproc", a.mesh
    cells = pd.read_csv(t / "static/recovered_cells.csv").cell.values
    rows = compare(t / f"control/{m}.init.nc", p / f"init_20211021/{m}.init.nc", cells, "control x production init")
    rows += compare(t / f"init/{m}.init.nc", t / f"control/{m}.init.nc", cells, "test x control init")
    rows += compare(t / f"sfc/{m}.sfc_update.nc", p / f"sfc_block1/{m}.sfc_update.nc", cells, "test x production sfc_update")
    d = pd.DataFrame(rows, columns=["pair", "field", "max_abs", "max_field", "cells", "cells_outside_recovered", "note"])
    d.to_csv(a.out, index=False, float_format="%.6g")
    for k in ("control x production init", "test x control init", "test x production sfc_update"):
        q = d[d.pair == k]
        print(f"{k}: {len(q)} fields differ"); print(q.drop(columns="pair").to_string(index=False) if len(q) else "  identical")
    with Dataset(t / f"init/{m}.init.nc") as x:
        x.set_auto_mask(False)
        for v in ("tslb", "smois", "skintemp", "tmn", "sst", "vegfra"):
            if v in x.variables:
                z = np.moveaxis(x[v][:], x[v].dimensions.index("nCells"), 0)[cells]
                print(f"recovered cells, {v}: min {z.min():.3g} max {z.max():.3g} finite {np.isfinite(z).all()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
