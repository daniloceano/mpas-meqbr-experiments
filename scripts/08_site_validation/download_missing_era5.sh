#!/usr/bin/env bash
# MEQ-07.1: hourly ERA5 10/100 m wind for the 15 months missing from the site comparison.
# One request per month, one file per month. Each worker uses one CDS account and
# sends one request at a time; several workers share the list of months through
# claim folders, so no month is requested twice. The key is read from the given line
# of /p1-swell/danilocs/cds-keys (line 16 as in MEQ-06), exported only, never printed.
# If CDS refuses an account (403, disabled, suspended), every worker stops: a refused
# account is not replaced by another one.
#
#   taskset -c 23-27,50-55 nice -n 19 ionice -c3 bash download_missing_era5.sh \
#       <repo copy> <work dir> [key line, default 16] [PID to wait for]
set +u   # conda activation scripts use unbound variables
REPO=$1; WORK=$2; LINE=${3:-16}; WAITPID=${4:-}
DATA=/p1-swell/danilocs/mpas-meqbr-experiments/data/era5
PROD=/p1-swell/danilocs/MPAS-Research/runs/meqbr_05km_oval_meq02a/meq06_production/run
BASELINE_3H=64        # history files in 3 h (6 h baseline of 21.33 sim days/day)
MONTHS="2022-01 2022-02 2022-03 2022-04 2022-05 2022-06 2022-07 2022-08 2022-12 2023-01 2023-02 2023-03 2023-04 2023-05 2023-06"
CLAIMS=$WORK/era5_claims; HALT=$CLAIMS/HALT; mkdir -p "$CLAIMS"

source "$(conda info --base)/etc/profile.d/conda.sh"; conda activate cgfd-usp-mpas
export CDSAPI_URL=$(sed -n 's/^url: *//p' ~/.cdsapirc)
export CDSAPI_KEY=$(sed -n "${LINE}p" /p1-swell/danilocs/cds-keys | awk -F' - ' '{gsub(/[[:space:]]/,"",$1); print $1}')
export OMP_NUM_THREADS=1

say() { echo "$(date -u +%FT%TZ) [line $LINE] $*"; }
rate() { find "$PROD" -name 'history.*.nc' -mmin -180 | wc -l; }
if [ -n "$WAITPID" ]; then while kill -0 "$WAITPID" 2>/dev/null; do sleep 20; done; fi
for m in $MONTHS; do
    [ -s "$DATA/era5_wind_$m.nc" ] && continue
    [ -e "$HALT" ] && { say "HALT: $(cat "$HALT")"; exit 5; }
    mkdir "$CLAIMS/$m" 2>/dev/null || continue
    n=$(rate); say "$m production_3h=$n"
    if [ $((n * 100)) -lt $((BASELINE_3H * 95)) ]; then
        echo "production more than 5% below baseline" > "$HALT"; say "STOP: production more than 5% below baseline"; exit 3; fi
    kb=$(du -ck "$DATA"/era5_wind_????-??.nc 2>/dev/null | tail -1 | cut -f1)
    if [ "${kb:-0}" -gt $((3 * 1024 * 1024)) ]; then
        echo "monthly files exceed 3 GB" > "$HALT"; say "STOP: monthly files exceed 3 GB"; exit 4; fi
    for try in 1 2 3; do
        out=$CLAIMS/$m/attempt$try.log
        python "$REPO/scripts/01_extract/download_era5_periods.py" --month "$m" \
            --out-dir "$DATA" --meta-dir "$WORK/era5_metadata" > "$out" 2>&1 && { grep -a wrote "$out"; break; }
        say "$m attempt $try failed"; grep -a FAILED "$out" | cut -c1-300
        if grep -aqiE '\b40[13]\b|disabled|suspended' "$out"; then
            echo "account on line $LINE refused" > "$HALT"; say "STOP: account refused"; exit 6; fi
        sleep 120
    done
done
say "DONE production_3h=$(rate)"
