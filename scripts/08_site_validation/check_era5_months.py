#!/usr/bin/env python
"""MEQ-07.1 — integrity of the monthly ERA5 files and coverage of the 20 months.

    python check_era5_months.py <data/era5 dir> <out.csv>
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

d, out = Path(sys.argv[1]), Path(sys.argv[2])
ref = xr.open_dataset(d / "era5_wind_2021.nc")
rows, all_times, bad = [], [], 0
for p in sorted(d.glob("era5_wind_????-??.nc")) + [d / "era5_wind_2021.nc", d / "era5_wind_2022.nc"]:
    ds = xr.open_dataset(p).load()
    tname = "valid_time" if "valid_time" in ds.coords else "time"
    t = pd.DatetimeIndex(ds[tname].values)
    all_times.append(t)
    expver = ""
    if "expver" in ds.variables:
        expver = " ".join(sorted({str(v) for v in np.atleast_1d(ds["expver"].values)}))
    row = dict(file=p.name, size_bytes=p.stat().st_size, md5=hashlib.md5(p.read_bytes()).hexdigest(),
               first=t.min(), last=t.max(), hours=len(t), duplicated=int(t.duplicated().sum()),
               variables=" ".join(sorted(ds.data_vars)),
               nan=int(sum(int(np.isnan(ds[v].values).sum()) for v in ds.data_vars
                           if ds[v].dtype.kind == "f")),
               same_grid=bool(ds.latitude.equals(ref.latitude) and ds.longitude.equals(ref.longitude)),
               expver=expver)
    month = p.stem.rsplit("_", 1)[1]
    if "-" in month:
        want = pd.date_range(month + "-01", periods=pd.Period(month).days_in_month * 24, freq="h")
        row["ok"] = (t.equals(want) and row["nan"] == 0 and row["same_grid"]
                     and row["variables"] == "u10 u100 v10 v100")
        bad += not row["ok"]
    rows.append(row)
    ds.close()
pd.DataFrame(rows).to_csv(out, index=False)
times = all_times[0].append(all_times[1:])
window = pd.date_range("2021-11-01", "2023-06-30 23:00", freq="h")
inside = times[(times >= window[0]) & (times <= window[-1])]
print(pd.DataFrame(rows).drop(columns=["md5"]).to_string(index=False))
print(f"window hours={len(window)} covered={inside.nunique()} duplicated={inside.duplicated().sum()} "
      f"bad_months={bad}")
raise SystemExit(0 if bad == 0 and inside.nunique() == len(window) and not inside.duplicated().any() else 1)
