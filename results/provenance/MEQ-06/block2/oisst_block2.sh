#!/usr/bin/env bash
# MEQ-06.9 — OISST v2.1 download + coastal-safe conversion for block 2 (copy of oisst_block1.sh),
# written only under the production dir.
set -uo pipefail
set +u; source "$(conda info --base)/etc/profile.d/conda.sh"; conda activate cgfd-usp-mpas; set -u
P=/p1-swell/danilocs/MPAS-Research/runs/meqbr_05km_oval_meq02a/meq06_production
U=/p1-swell/danilocs/MPAS-Research/usp-utils/pre_proc/real_data
ts() { date -u +%Y-%m-%dT%H:%M:%SZ; }
sha256sum "$U/oisst_to_intermediate.py" "$U/oisst_land_fill.py" "$U/download_oisst.py" > "$P/records/oisst_converter_sha256_block2.txt"
echo "[$(ts)] START download"; t0=$(date +%s)
python "$U/download_oisst.py" --start 2023-07-01 --end 2023-12-01 --outdir "$P/met_data/oisst_block2"
echo "[$(ts)] END download rc=$? $(( $(date +%s)-t0 ))s"
echo "[$(ts)] START convert"; t0=$(date +%s)
python "$U/oisst_to_intermediate.py" --indir "$P/met_data/oisst_block2" --start 2023-07-01 --end 2023-12-01 --outdir "$P/oisst_corrected_block2"
echo "[$(ts)] END convert rc=$? $(( $(date +%s)-t0 ))s"
# Overlap day must equal block 1; new days are hard-linked into oisst_corrected (ln never overwrites).
cmp "$P/oisst_corrected/SST:2023-07-01_00" "$P/oisst_corrected_block2/SST:2023-07-01_00" && echo "OVERLAP 2023-07-01 identical" || { echo "OVERLAP 2023-07-01 DIFFERENT"; exit 1; }
for f in "$P"/oisst_corrected_block2/SST:*; do b=$(basename "$f"); [ -e "$P/oisst_corrected/$b" ] || ln "$f" "$P/oisst_corrected/$b"; done
echo "raw=$(ls "$P/met_data/oisst_block2" | grep -c '\.nc$') prelim=$(ls "$P/met_data/oisst_block2" | grep -c preliminary) sst_block2=$(ls "$P/oisst_corrected_block2" | wc -l)/154 sst_total=$(ls "$P/oisst_corrected" | grep -c '^SST:')/772"
echo "[$(ts)] ALL DONE"
