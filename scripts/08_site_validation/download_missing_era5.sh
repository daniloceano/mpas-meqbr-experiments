#!/usr/bin/env bash
# MEQ-07.1: hourly ERA5 10/100 m wind for the 15 months missing from the site comparison.
# One process on Swell, one request per month. CDS key read from line 16 of
# /p1-swell/danilocs/cds-keys (as in MEQ-06), exported only, never printed.
#
#   taskset -c 23-27,50-55 nice -n 19 ionice -c3 bash download_missing_era5.sh <repo copy> <work dir>
set +u   # conda activation scripts use unbound variables
REPO=$1; WORK=$2
DATA=/p1-swell/danilocs/mpas-meqbr-experiments/data/era5
PROD=/p1-swell/danilocs/MPAS-Research/runs/meqbr_05km_oval_meq02a/meq06_production/run
BASELINE_3H=64        # history files in 3 h (6 h baseline of 21.33 sim days/day)
MONTHS="2022-01 2022-02 2022-03 2022-04 2022-05 2022-06 2022-07 2022-08 2022-12 2023-01 2023-02 2023-03 2023-04 2023-05 2023-06"

source "$(conda info --base)/etc/profile.d/conda.sh"; conda activate cgfd-usp-mpas
export CDSAPI_URL=$(sed -n 's/^url: *//p' ~/.cdsapirc)
export CDSAPI_KEY=$(sed -n 16p /p1-swell/danilocs/cds-keys | awk -F' - ' '{gsub(/[[:space:]]/,"",$1); print $1}')
export OMP_NUM_THREADS=1

rate() { find "$PROD" -name 'history.*.nc' -mmin -180 | wc -l; }
for m in $MONTHS; do
    n=$(rate); echo "$(date -u +%FT%TZ) $m production_3h=$n"
    if [ $((n * 100)) -lt $((BASELINE_3H * 95)) ]; then echo "STOP: production more than 5% below baseline"; exit 3; fi
    kb=$(du -ck "$DATA"/era5_wind_????-??.nc 2>/dev/null | tail -1 | cut -f1)
    if [ "${kb:-0}" -gt $((3 * 1024 * 1024)) ]; then echo "STOP: monthly files exceed 3 GB"; exit 4; fi
    for try in 1 2 3; do
        python "$REPO/scripts/01_extract/download_era5_periods.py" --month "$m" \
            --out-dir "$DATA" --meta-dir "$WORK/era5_metadata" && break
        echo "$m attempt $try failed"; sleep 120
    done
done
echo "$(date -u +%FT%TZ) DONE production_3h=$(rate)"
