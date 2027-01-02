#!/usr/bin/env bash
# MEQ-07.2 — EXP03 with the corrected land mask, 2021-10-21 to 2021-12-01.
# Same executable, namelist, streams, LBC, partition and core pinning as the production;
# only init.nc and sfc_update.nc change. Reference: the production itself, same hours.
#
#   ./run_test.sh --check     # test every guard, write nothing, start nothing
#   MEQ_MASK_TEST_AUTHORIZED=<who, date> nohup ./run_test.sh --run > run_test.log 2>&1 &
#   ... --run --resume        # continue from the last restart after a failure
#
# Refuses to start without the authorisation, while any atmosphere_model is running, or if
# an input is missing or changed since prepare.sh. Never deletes anything.
set -uo pipefail
M=meqbr_05km_oval_meq02a
E=/p1-swell/danilocs/MPAS-Research/runs/$M
P=$E/meq06_production
REF=$E/20211101_20211201
T=${MEQ_MASK_TEST_DIR:-/p1-swell/danilocs/meq07_2_mask_test}
R=$T/run
START=2021-10-21_00:00:00 DAYS=41
MODE=""; RESUME=0
for a in "$@"; do case $a in --check) MODE=check;; --run) MODE=run;; --resume) RESUME=1;; *) echo "bad arg $a" >&2; exit 2;; esac; done
[ -n "$MODE" ] || { sed -n 2,13p "$0"; exit 2; }
ts() { date -u +%Y-%m-%dT%H:%M:%SZ; }
log() { echo "[$(ts)] $*"; }
bad=0; guard() { if [ "$1" -eq 0 ]; then log "ok      $2"; else log "REFUSE  $2"; bad=1; fi; }

[ -n "${MEQ_MASK_TEST_AUTHORIZED:-}" ]; guard $? "authorisation in MEQ_MASK_TEST_AUTHORIZED"
! ps -eo comm= | grep -q '^atmosphere_mode'; guard $? "no atmosphere_model running"      # the kernel cuts names at 15 characters
! pgrep -f 'bash .*production\.sh' > /dev/null; guard $? "no production driver running"   # between two legs there is no model process
awk '{exit !($1 < 12)}' /proc/loadavg; guard $? "load below 12 (now $(cut -d' ' -f1 /proc/loadavg))"
[ "$(df -BG --output=avail "$T" | tail -1 | tr -dc 0-9)" -gt 500 ]; guard $? "more than 500 GB free"
( cd "$T" && md5sum --status -c inputs.md5 2>/dev/null ); guard $? "init, sfc_update and static match inputs.md5"
n=$(ls "$P"/preproc/lbc_2021-10/lbc.*.nc "$P"/preproc/lbc_2021-11/lbc.*.nc 2>/dev/null | xargs -n1 basename | sort -u | wc -l)
[ "$n" -eq 165 ]; guard $? "165 boundary files, 6-hourly, 2021-10-21 00 to 2021-12-01 00 (found $n)"
[ "$(md5sum < "$P/run/atmosphere_model")" = "$(awk '$2=="atmosphere_model"{print $1}' "$P/records/production_config_md5.txt")  -" ]; guard $? "same executable as the production"
if [ "$RESUME" -eq 0 ]; then ! ls "$R"/history.*.nc > /dev/null 2>&1; guard $? "run folder has no output yet"; fi
[ "$bad" -eq 0 ] || { log "not started"; exit 3; }
[ "$MODE" = check ] && { log "all guards pass; nothing started"; exit 0; }

source "$HOME/mpas-build/mpas_build_env.sh"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
PIN=$(grep -m1 '^PIN=' "$P/production.sh" | cut -d'"' -f2)
mkdir -p "$R"; cd "$R"
echo "$(ts) $MEQ_MASK_TEST_AUTHORIZED" >> "$T/authorization.txt"
for f in "$P"/run/*; do b=$(basename "$f")          # tables, stream lists, partition: as in the production
  case "$b" in history.*|restart.*|restart_timestamp|lbc.*|diag.*|log.*|mpas.out|*.init.nc|*.sfc_update.nc|namelist.atmosphere*) ;;
    *) [ -f "$f" ] || continue; if [ -L "$f" ]; then ln -sfn "$(readlink -f "$f")" .; else cp -n "$f" .; fi ;; esac
done
ln -sfn "$T/init/$M.init.nc" .; ln -sfn "$T/sfc/$M.sfc_update.nc" .
for f in "$P"/preproc/lbc_2021-1[01]/lbc.*.nc; do ln -sfn "$f" .; done
st=$START; d=${DAYS}_00:00:00; rs=false
if [ "$RESUME" -eq 1 ]; then
  lr=$(ls restart.*.nc | sed 's/restart\.\(.*\)\.nc/\1/' | sort | tail -1); [ -n "$lr" ] || { log "STOP: no restart"; exit 5; }
  st=$(echo "$lr" | sed 's/\.\(..\)\.\(..\)$/:\1:\2/'); rs=true
  s=$(( $(date -u -d "2021-12-01" +%s) - $(date -u -d "$(echo "$st" | tr _ ' ')" +%s) )); d=$(printf "%d_%02d:00:00" $((s/86400)) $((s%86400/3600)))
fi
sed -e "s/config_start_time = .*/config_start_time = '$st'/" -e "s/config_run_duration = .*/config_run_duration = '$d'/" \
    -e "s/config_do_restart = .*/config_do_restart = $rs/" "$REF/namelist.atmosphere" > namelist.atmosphere
diff "$REF/namelist.atmosphere" namelist.atmosphere > "$T/namelist.diff"; diff "$P/run/streams.atmosphere" streams.atmosphere > "$T/streams.diff"
log "START $st for $d, restart=$rs"; t0=$(date +%s)
mpiexec -n 90 -bind-to "user:$PIN" ./atmosphere_model > mpas.out 2>&1 < /dev/null; rc=$?
nerr=$(grep -E "^ *(Error|Critical error) messages =" log.atmosphere.0000.out | awk '{s+=$NF} END{print s+0}')
log "END rc=$rc errors=$nerr wall=$(( $(date +%s) - t0 )) s, history files: $(ls history.*.nc | wc -l)"
[ "$rc" -eq 0 ] && [ "$nerr" -eq 0 ] && [ -e restart.2021-12-01_00.00.00.nc ] && log DONE || { log "STOP: incomplete"; exit 6; }
