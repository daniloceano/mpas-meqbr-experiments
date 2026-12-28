# MEQ-06.9: after OISST, full-span sfc_update (block 1 + 2), SST gate and comparison with block 1.
set -u; set +u; source $(conda info --base)/etc/profile.d/conda.sh; conda activate cgfd-usp-mpas; set -u
P=/p1-swell/danilocs/MPAS-Research/runs/meqbr_05km_oval_meq02a/meq06_production; cd $P; M=meqbr_05km_oval_meq02a
until grep -qE 'ALL DONE|DIFFERENT' logs/oisst_block2.log; do pgrep -f '[o]isst_block2.sh' >/dev/null || { sleep 3; grep -q 'ALL DONE' logs/oisst_block2.log || { echo "@OISST script ended without ALL DONE"; tail -5 logs/oisst_block2.log | sed 's/^/@ /'; exit 1; }; }; sleep 10; done
tail -4 logs/oisst_block2.log | sed 's/^/@ /'
echo "@QC lines: $(grep -c '\[QC\] coastal-safe SST' logs/oisst_block2.log)"
grep -q 'sst_block2=154/154 sst_total=772/772' logs/oisst_block2.log || { echo "@STOP: OISST incomplete"; exit 1; }
pgrep -f '[a]tmosphere_model$' >/dev/null && { echo "@STOP: atmosphere_model running"; exit 1; }
nice -n 19 ./preproc_prod.sh --name sfc_blocks1_2 --cases 8 --start 2021-10-21_00:00:00 --stop 2023-12-01_00:00:00 > logs/preproc_sfc_blocks1_2.log 2>&1; echo "@case8 rc=$?"; tail -2 logs/preproc_sfc_blocks1_2.log | sed 's/^/@ /'
F=preproc/sfc_blocks1_2/$M.sfc_update.nc
python sst_gate_files.py /p1-swell/danilocs/mpas-meqbr-experiments $(readlink -f preproc/sfc_blocks1_2/$M.static.nc) $F > logs/sst_gate_blocks1_2.log 2>&1; echo "@gate rc=$?"; sed 's/^/@ /' logs/sst_gate_blocks1_2.log
python - $F preproc/sfc_block1/$M.sfc_update.nc <<'PY' | tee records/sfc_blocks1_2_vs_block1.txt | sed 's/^/@ /'
import sys, numpy as np
from netCDF4 import Dataset
a,b=[Dataset(f) for f in sys.argv[1:3]]
for d in (a,b): d.set_auto_mask(False)
tx=lambda d:[b"".join(x).decode().strip("\x00 ") for x in d["xtime"][:]]
ta,tb=tx(a),tx(b); ia=[ta.index(t) for t in tb]
print("records new",len(ta),ta[0],ta[-1],"| block 1",len(tb),tb[0],tb[-1],"| common",len(ia))
print("variables equal set:",set(a.variables)==set(b.variables))
for v in b.variables:
    if "Time" in b[v].dimensions: same=all(a[v][i].tobytes()==b[v][j].tobytes() for j,i in enumerate(ia))
    else: same=a[v][:].tobytes()==b[v][:].tobytes()
    print(v,"identical in all common times" if same else "DIFFERENT")
PY
echo "@ $(stat -c %s $F) $(md5sum $F)"; md5sum preproc/sfc_block1/$M.sfc_update.nc | sed 's/^/@ /'; echo @END
