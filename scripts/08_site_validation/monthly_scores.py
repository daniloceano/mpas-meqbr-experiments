#!/usr/bin/env python
"""MEQ-07.1 — month-by-month EXP03 × ERA5 × observations at Porto-Ilha and P1.

Reuses ``analyze_sites.py`` unchanged (same QC, pairing, bootstrap and seed),
only replacing its month groups by one group per calendar month.

    python monthly_scores.py --repo <code> --data <checkout> --series <dir> --out <new file.csv>
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze_sites  # noqa: E402


def month_groups(t: pd.DatetimeIndex) -> dict:
    ym = t.strftime("%Y-%m")
    return {f"mes_{m}": (ym == m) for m in sorted(set(ym))}


def main() -> int:
    argv = sys.argv[1:]
    out = Path(argv[argv.index("--out") + 1])
    analyze_sites.groups = month_groups
    # Only the two long profilers are kept, so skip the stations and the diurnal bootstrap.
    analyze_sites.diurnal = lambda t, series: (None, [])
    sys.path.insert(0, str(Path(argv[argv.index("--repo") + 1]) / "src"))
    from mpas_meqbr import config
    cfg = config.load_config()
    cfg.surface["stations"] = []
    config.load_config = lambda *args, **kw: cfg
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        sys.argv[sys.argv.index("--out") + 1] = tmp
        analyze_sites.main()
        s = pd.read_csv(Path(tmp) / "scores.csv")
    s = s[s.instrument.isin(["LPI_LiDAR", "P1_SODAR"]) & (s["sample"] == "comum_era5")]
    s.to_csv(out, index=False, float_format="%.4f")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
