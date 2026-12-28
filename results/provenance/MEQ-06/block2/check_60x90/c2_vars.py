"""MEQ-06.10 C2 — value comparison of init, sfc_update and LBC files whose MD5 differ (headers can differ alone)."""
import sys, os
from multiprocessing import get_context
import numpy as np
from netCDF4 import Dataset
R, P, O = sys.argv[1:4]; M = "meqbr_05km_oval_meq02a"
def cmp(ab):
    a, b, common = ab; bad = []; n = 0
    with Dataset(a) as x, Dataset(b) as y:
        for d in (x, y): d.set_auto_mask(False)
        if set(x.variables) != set(y.variables): bad.append("variable sets differ: " + ",".join(sorted(set(x.variables) ^ set(y.variables))))
        for v in sorted(set(x.variables) & set(y.variables)):
            p, q = x[v][:], y[v][:]; n += 1
            if common and "Time" in x[v].dimensions: m = min(len(p), len(q)); p, q = p[:m], q[:m]
            if p.tobytes() != q.tobytes():
                e = np.abs(p.astype(float) - q.astype(float)) if p.dtype.kind in "fi" and p.shape == q.shape else None
                bad.append(f"{v}(max {np.nanmax(e):.3g}, n {int((e > 0).sum())}/{e.size})" if e is not None else v)
        attrs = [k for k in set(x.ncattrs()) | set(y.ncattrs()) if str(getattr(x, k, None)) != str(getattr(y, k, None))]
    return os.path.basename(a), n, bad, attrs
jobs = [(f"{R}/{M}.init.nc", f"{P}/run/{M}.init.nc", False), (f"{R}/{M}.sfc_update.nc", f"{P}/preproc/sfc_block1/{M}.sfc_update.nc", True)]
for f in sorted(os.listdir(R)):
    if f.startswith("lbc.2021") and f <= "lbc.2021-12-01_00.00.00.nc":
        mo = f[4:11] if f[4:11] != "2021-12" else "2021-11"
        jobs.append((f"{R}/{f}", f"{P}/preproc/lbc_{mo}/{f}", False))
with get_context("fork").Pool(10) as pool: res = pool.map(cmp, jobs, chunksize=4)
out = []
for f, n, bad, at in res[:2]: out.append(f"{f}: {n} variables; value differences: {bad or 'none'}; global attributes that differ: {at}")
L = res[2:]; b = [r for r in L if r[2]]
out.append(f"LBC: {len(L)} files, {len(L) - len(b)} with all values identical, {len(b)} different; attributes that differ: {sorted({a for r in L for a in r[3]})}")
names = sorted({x.split("(")[0] for r in b for x in r[2]})
out.append(f"variables that differ in any LBC file: {names} ({res[2][1]} variables per file)")
out += [f"  {r[0]}: {r[2]}" for r in (b[:2] + b[-1:])]
open(f"{O}/c2_values.txt", "w").write("\n".join(out) + "\n"); print("\n".join(out))
