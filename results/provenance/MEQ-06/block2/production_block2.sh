#!/usr/bin/env bash
# MEQ-06.10 — EXP03 production, block 2: 2023-07-01 00 -> 2023-12-01 00 UTC (authorized 2026-12-28, DEC-MEQ-007).
# Copy of the block 1 driver (production.sh, MEQ-06.7). Same namelist/streams, 90 ranks, part.90, P90C pinning,
# hourly output, daily restart, same run dir. What changes: period, sfc_update (blocks 1+2), and safeguards:
#   - preflight: MD5 of starting restart, partition, executable, streams, stream lists and sfc_update;
#   - low load and > 10 TB free before the first model start; > 10 TB before every leg;
#   - after the first 24 simulated hours: check24.py (invalid values -> model stopped and STOP);
#   - restarts/history of block 2 left truncated by a crash are MOVED to block2/truncated (never deleted);
#   - the loop reads the leg list on fd 3 and mpiexec gets /dev/null, so the 2026-11-23 bug (mpiexec consuming
#     the leg list from stdin) cannot recur; final message only after checking the end restart.
# Leg N starts only when manifests/lbc_manifest_N is PRONTO. Failure: max 2 resumes per leg from the last good
# restart; instability or repeated error: STOP. Never deletes anything. Runs detached on Swell:
#   setsid nohup block2/production.sh >> logs/production_block2.log 2>&1 < /dev/null &
#   block2/production.sh --check     (preflight only, starts nothing)
set -uo pipefail
source "$HOME/mpas-build/mpas_build_env.sh"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
REG=/p1-swell/danilocs/MPAS-Research/runs/meqbr_05km_oval_meq02a
REF=$REG/20211101_20211201
P=$REG/meq06_production
R=$P/run
M=meqbr_05km_oval_meq02a
PIN="0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,56,57,58,59,60,61,62,63,64,65,66,67,68,69,70,71,72,73,74,75,76,77,78,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,47,48,49,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105"
START_AT="2023-07-01"
STOP_AT="2023-12-01 00:00"
RST_MD5=f5e699504baa15bff830eda888bb86b5; RST_B=2284781648; HIST_B=192475360
SFC=$P/preproc/sfc_blocks1_2/$M.sfc_update.nc; SFC_MD5=31e536c5595d7dcdb2215841d398e0c8
PART_MD5=c7f544ee01f011b95927463c1ac9359c
MAX_LOAD=20; MIN_TB=10
PY=/home/danilocs/.conda/envs/cgfd-usp-mpas/bin/python
ts() { date -u +%Y-%m-%dT%H:%M:%SZ; }
log() { echo "[$(ts)] $*"; }
mkdir -p "$R" "$P/records/legs"

md() { md5sum < "$1" | cut -c1-32; }
preflight() {
  local bad=0
  [ "$(md "$R/restart.${START_AT}_00.00.00.nc")" = "$RST_MD5" ] || { log "PREFLIGHT starting restart MD5 mismatch"; bad=1; }
  [ "$(md "$R/$M.graph.info.part.90")" = "$PART_MD5" ] || { log "PREFLIGHT part.90 MD5 mismatch"; bad=1; }
  [ "$(md "$SFC")" = "$SFC_MD5" ] || { log "PREFLIGHT sfc_update MD5 mismatch"; bad=1; }
  (cd "$R" && md5sum -c --quiet "$P/records/production_config_md5.txt") || { log "PREFLIGHT config differs from block 1"; bad=1; }
  grep -q '^GATE: PASS' "$P/logs/sst_gate_blocks1_2.log" || { log "PREFLIGHT SST gate is not PASS"; bad=1; }
  [ -x "$PY" ] || { log "PREFLIGHT python not found"; bad=1; }
  [ $bad -eq 0 ] && log "PREFLIGHT ok: restart $RST_MD5, part.90, sfc_update, executable, streams, SST gate"
  return $bad
}
free_tb() { df -B1000000000000 --output=avail "$P" | tail -1 | tr -d ' '; }
cd "$R"

legs() {  # month tag, start, end
  local t="$START_AT"
  while [ "$(date -u -d "$t" +%s)" -lt "$(date -u -d "$STOP_AT" +%s)" ]; do
    local n; n=$(date -u -d "$t +1 month" +%Y-%m-%d); echo "${t:0:7} $t $n"; t=$n
  done
}
dur() { local s=$(( ($(date -u -d "$2" +%s) - $(date -u -d "$1" +%s)) )); printf "%d_%02d:%02d:00" $((s/86400)) $((s%86400/3600)) $((s%3600/60)); }
last_restart() { find . -maxdepth 1 -name 'restart.*.nc' -size "${RST_B}c" | sed 's/.*restart\.\(.*\)\.nc/\1/' | sort | tail -1; }  # last complete one
quarantine() {  # block 2 files with the wrong size (writing interrupted) are moved, so the rerun can write them
  local f b
  for f in restart.2023-0[7-9]* restart.2023-1* history.2023-0[7-9]* history.2023-1*; do
    [ -e "$f" ] || continue; b=$HIST_B; case $f in restart.*) b=$RST_B;; esac
    if [ "$(stat -c %s "$f")" != "$b" ]; then mkdir -p "$P/block2/truncated"; mv -n "$f" "$P/block2/truncated/$f.$(date -u +%Y%m%dT%H%M%S)"; log "QUARANTINE $f"; fi
  done
}
rtime() { echo "$1" | sed 's/_\(..\)\.\(..\)\.\(..\)/ \1:\2/'; }

status() {
  local lr; lr=$(last_restart)
  log "STATUS sim=$(ls history.*.nc 2>/dev/null | sort | tail -1 | cut -d. -f2) last_restart=${lr:-none} load=$(cut -d' ' -f1-3 /proc/loadavg) disk_free=$(df -h "$P" | awk 'NR==2{print $4}') run_size=$(du -sh "$R" 2>/dev/null | cut -f1)"
}

retention() {  # keep restart of day 1 of each month + 3 most recent; list the rest (no deletion)
  local all keep
  all=$(ls restart.*.nc 2>/dev/null | sort)
  keep=$( { echo "$all" | grep -E 'restart\.....-..-01_00'; echo "$all" | tail -3; } | sort -u)
  comm -23 <(echo "$all") <(echo "$keep") | sed '/^$/d' > "$P/records/restarts_deletable_pending_authorization.txt"
}

check24() {  # once, after the first 24 simulated hours (file of the next hour exists, so the last one is complete)
  [ -e "$P/block2/check24.done" ] && return 0
  [ -e history.2023-07-02_01.00.00.nc ] || return 0
  touch "$P/block2/check24.done"
  taskset -c 23-27,50-55 nice -n 19 "$PY" "$P/block2/check24.py" "$R" "$P/block2/check24.txt" > "$P/block2/check24.out" 2>&1; local c=$?
  log "CHECK24 rc=$c $(tail -1 "$P/block2/check24.txt" 2>/dev/null)"
  if [ $c -eq 2 ]; then touch "$P/block2/check24.FAIL"; kill "$1"; fi
}

run_leg() {  # tag start end
  local tag=$1 s=$2 e=$3 man="$P/manifests/lbc_manifest_$1.txt" attempt=0 w=0
  local end_restart="restart.${e}_00.00.00.nc"
  [ "$(stat -c %s "$end_restart" 2>/dev/null)" = "$RST_B" ] && { log "SKIP $tag (already done)"; return 0; }
  while ! grep -q '^status: PRONTO' "$man" 2>/dev/null; do
    grep -q '^status: FALHA' "$man" 2>/dev/null && { log "STOP: manifest $tag FALHA"; exit 4; }
    [ $((w % 24)) -eq 0 ] && log "WAIT $tag: manifest not PRONTO (load=$(cut -d' ' -f1-3 /proc/loadavg) free=$(free_tb)TB)"
    w=$((w+1)); sleep 300
  done
  [ "$(free_tb)" -gt $MIN_TB ] || { log "STOP: only $(free_tb) TB free"; exit 8; }
  if [ "$tag" = "${START_AT:0:7}" ]; then w=0
    while [ "$(cut -d' ' -f2 /proc/loadavg | cut -d. -f1)" -ge $MAX_LOAD ] || pgrep -f 'atmosphere_model$' > /dev/null; do
      [ $((w % 6)) -eq 0 ] && log "WAIT $tag: load $(cut -d' ' -f1-3 /proc/loadavg) >= $MAX_LOAD or another atmosphere_model running"; w=$((w+1)); sleep 300
    done
  fi
  for f in "$P"/preproc/lbc_"$tag"/lbc.*.nc; do ln -sfn "$f" .; done
  while :; do
    local st do_r lr; quarantine
    lr=$(last_restart)
    if [[ -z "$lr" || "$lr" < "${s}_00.00.00" || ! "$lr" < "${e}_00.00.00" ]]; then log "STOP: last restart '$lr' outside leg $tag"; exit 5; fi
    st="$(echo "$lr" | sed 's/\.\(..\)\.\(..\)$/:\1:\2/')"; do_r=true
    local stsec; stsec=$(rtime "$(echo "$st" | sed 's/:\(..\):\(..\)$/.\1.\2/')");
    local d; d=$(dur "$stsec" "$e 00:00")
    sed -e "s/config_start_time = .*/config_start_time = '$st'/" \
        -e "s/config_run_duration = .*/config_run_duration = '$d'/" \
        -e "s/config_do_restart = .*/config_do_restart = $do_r/" "$REF/namelist.atmosphere" > namelist.atmosphere
    local L="$P/records/legs/${tag}_a${attempt}"; mkdir -p "$L"
    diff "$REF/namelist.atmosphere" namelist.atmosphere > "$L/namelist.diff"
    md5sum namelist.atmosphere "$man" > "$L/config_md5.txt"
    echo "mpiexec -n 90 -bind-to user:$PIN ./atmosphere_model" > "$L/mpiexec_cmd.txt"
    log "START $tag attempt=$attempt start=$st duration=$d do_restart=$do_r load=$(cut -d' ' -f1-3 /proc/loadavg)"
    local t0; t0=$(date +%s)
    mpiexec -n 90 -bind-to user:$PIN ./atmosphere_model > mpas.out 2>&1 < /dev/null 3<&- &
    local pid=$!
    local k=0; while kill -0 "$pid" 2>/dev/null; do sleep 60; check24 "$pid"; k=$((k+1)); [ $((k % 360)) -eq 0 ] && status; done
    wait "$pid"; local rc=$?
    [ -e "$P/block2/check24.FAIL" ] && { log "STOP: invalid values in the first 24 h (block2/check24.txt)"; exit 9; }
    local dt=$(( $(date +%s) - t0 ))
    cp -f log.atmosphere.0000.out "$L/" 2>/dev/null; cp -f mpas.out "$L/" 2>/dev/null; echo "$dt" > "$L/wall_s.txt"
    local nerr; nerr=$(grep -E "^ *(Error|Critical error) messages =" log.atmosphere.0000.out 2>/dev/null | awk '{s+=$NF} END{print s+0}')
    log "END $tag attempt=$attempt rc=$rc errors=$nerr wall=${dt}s last_restart=$(last_restart)"
    retention
    if [ "$rc" -eq 0 ] && [ "$nerr" -eq 0 ] && [ -e "$end_restart" ]; then
      log "DONE $tag"; status; return 0
    fi
    if grep -qE "\bNaN\b|CFL|[Uu]nstable|[Ii]nstabil" log.atmosphere.0000.out 2>/dev/null; then
      log "STOP: possible numerical instability in $tag (see $L)"; exit 6
    fi
    attempt=$((attempt+1))
    [ "$attempt" -gt 2 ] && { log "STOP: $tag failed after 2 retries"; exit 7; }
    log "RETRY $tag from last restart $(last_restart)"
  done
}

if [ "${1:-}" = "--check" ]; then preflight; c=$?; legs; log "last complete restart: $(last_restart); free $(free_tb) TB; load $(cut -d' ' -f1-3 /proc/loadavg)"; exit $c; fi
exec 9> "$P/block2/driver.lock"; flock -n 9 || { log "ABORT: another block 2 driver is running"; exit 3; }
log "BEGIN production block 2 (stop at $STOP_AT) load=$(cut -d' ' -f1-3 /proc/loadavg)"
preflight || { log "STOP: preflight failed"; exit 2; }
ln -sfn "$SFC" "$R/$M.sfc_update.nc"; log "SFC_UPDATE link -> $(readlink "$R/$M.sfc_update.nc")"
while read -r -u 3 tag s e; do run_leg "$tag" "$s" "$e"; done 3< <(legs)
if [ "$(stat -c %s "restart.${STOP_AT:0:10}_00.00.00.nc" 2>/dev/null)" = "$RST_B" ]; then log "REACHED $STOP_AT — mandatory stop (decision point 2)"; else log "STOP: leg loop ended before $STOP_AT (driver error)"; fi; status
