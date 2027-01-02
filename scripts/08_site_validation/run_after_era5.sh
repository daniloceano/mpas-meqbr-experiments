#!/usr/bin/env bash
# MEQ-07.1: checks and tables once every ERA5 month is on disk. Stops at the first failure.
#   run_after_era5.sh <checkout with data/> <work dir> <new output dir>
# <work dir> holds repo/, series/ and results/ (reference tables of PR 45). One process, low priority.
set -euo pipefail
DATA=$1; W=$2; OUT=$3; S=$W/repo/scripts/08_site_validation
PY=${PYTHON:-/opt/anaconda3/bin/python3}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONWARNINGS=ignore
run() { echo "$(date -u +%FT%TZ) $1"; taskset -c 23-27,50-55 nice -n 19 ionice -c3 "$PY" "$S/$1" "${@:2}"; }
mkdir "$OUT"
[ "${SKIP_FILE_CHECK:-0}" = 1 ] || run check_era5_months.py "$DATA/data/era5" "$OUT/era5_months_check.csv"
run analyze_sites.py --repo "$W/repo" --data "$DATA" --series "$W/series" --out "$OUT"
run regression_check.py "$W/results" "$OUT"
run monthly_scores.py --repo "$W/repo" --data "$DATA" --series "$W/series" --out "$OUT/scores_monthly.csv"
run site_diagnostics.py --repo "$W/repo" --data "$DATA" --series "$W/series" --out "$OUT/site_diagnostics.json"
echo "$(date -u +%FT%TZ) done"
