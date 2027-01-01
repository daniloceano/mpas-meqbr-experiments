#!/usr/bin/env python
"""MEQ-07.1 — do the conclusions depend on how the bootstrap treats data gaps?

The reference intervals (MEQ-04 routine, kept unchanged) draw only uninterrupted
24 h blocks, so hours close to gaps are under-represented and the interval may
exclude its own estimate where gaps are frequent (P1 SODAR). Here the same scores
are recomputed drawing whole UTC days with every valid hour they have. Same
pairing, groups, seed and number of draws; estimates are identical, only the
intervals change.

    python bootstrap_sensitivity.py --repo <code> --data <checkout> --series <dir> --out <new file.csv>
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze_sites  # noqa: E402


def day_blocks(t, block):
    t = pd.DatetimeIndex(t)
    codes = pd.factorize(t.floor("D"))[0]
    return [np.flatnonzero(codes == c) for c in range(codes.max() + 1)]


def resample_days(t, block, rng, cand):
    n, out, size = len(t), [], 0
    while size < n:
        pick = cand[rng.integers(len(cand))]
        out.append(pick)
        size += len(pick)
    return np.concatenate(out)[:n]


def main() -> int:
    argv = sys.argv
    out = Path(argv[argv.index("--out") + 1])
    sys.path.insert(0, str(Path(argv[argv.index("--repo") + 1]) / "src"))
    from mpas_meqbr import metrics
    metrics._contiguous_block_indices = day_blocks
    metrics._gap_aware_resample_indices = resample_days
    analyze_sites.diurnal = lambda t, series: (None, [])
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        argv[argv.index("--out") + 1] = tmp
        analyze_sites.main()
        s = pd.read_csv(Path(tmp) / "scores.csv")
    s[s["sample"] == "comum_era5"].to_csv(out, index=False, float_format="%.4f")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
