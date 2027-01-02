#!/usr/bin/env bash
# MEQ-07.2 — everything the corrected-mask test needs, short of the simulation.
# One process, nice 19, on one core that the production leaves free. Writes only to
# $T; reads the production inputs. Never overwrites: a stage whose output exists is skipped.
#
#   ./prepare.sh            # geog donor merge init sfc control check
#   ./prepare.sh init sfc   # selected stages
#
# control = init.nc rebuilt here from the ORIGINAL static.nc. Compared with the production
# init.nc it tells whether this 1-process chain reproduces the 60-process one.
set -euo pipefail
source "$HOME/mpas-build/mpas_build_env.sh"
export OMP_NUM_THREADS=1
M=meqbr_05km_oval_meq02a
MPAS=/p1-swell/danilocs/MPAS-Research
E=$MPAS/runs/$M
P=$E/meq06_production
T=${MEQ_MASK_TEST_DIR:-/p1-swell/danilocs/meq07_2_mask_test}
HERE=$(cd "$(dirname "$0")" && pwd)
PY=${PYTHON:-/opt/anaconda3/bin/python3}
CORE=${CORE:-55,111}
START=2021-10-21_00:00:00 STOP=2021-12-01_00:00:00
LOW="taskset -c $CORE nice -n 19 ionice -c3"
ts() { date -u +%Y-%m-%dT%H:%M:%SZ; }
log() { echo "[$(ts)] $*"; }

run_init() {  # dir
  ( cd "$1"; t0=$(date +%s)
    $LOW mpiexec -n 1 -bind-to none ./init_atmosphere_model > run.out 2>&1 < /dev/null || { log "FAILED $1"; exit 1; }
    n=$(grep -E "^ *(Error|Critical error) messages =" log.init_atmosphere.0000.out | awk '{s+=$NF} END{print s+0}')
    [ "$n" -eq 0 ] || { log "FAILED $1: $n errors"; exit 1; }
    log "$(basename "$1") done in $(( $(date +%s) - t0 )) s" )
}
link_common() {  # dir, files copied by reference from the production preprocessing
  for f in "$P"/preproc/init_20211021/{*.TBL,RRTMG_*,CAM_*,CCN_*,zeta_wind.txt,init_atmosphere_model}; do
    [ -e "$f" ] && ln -sfn "$(readlink -f "$f")" "$1/"; done
}
case_dir() {  # name case static
  local w=$T/$1 c=$2 src=$P/preproc/$([ "$2" = 7 ] && echo init_20211021 || echo sfc_block1)
  mkdir -p "$w"; link_common "$w"; ln -sfn "$3" "$w/$M.static.nc"
  cp "$src/namelist.init_atmosphere.case$c" "$w/namelist.init_atmosphere"
  cp "$src/streams.init_atmosphere.case$c" "$w/streams.init_atmosphere"
  if [ "$c" = 8 ]; then   # same as the production, only shorter
    sed -i "s/config_stop_time = .*/config_stop_time = '$STOP'/" "$w/namelist.init_atmosphere"
    for d in $(seq 0 41); do f=$P/oisst_corrected/SST:$(date -u -d "2021-10-21 +$d day" +%Y-%m-%d)_00; [ -e "$f" ] && ln -sfn "$f" "$w/"; done
  fi
  for f in "$P"/preproc/init_20211021/{ERA5,SST}:*; do ln -sfn "$(readlink -f "$f")" "$w/"; done
}

mkdir -p "$T"/static
for s in ${@:-geog donor merge init sfc control check}; do case $s in
  geog)  [ -d "$T/geog" ] && { log "skip geog"; continue; }
         $LOW "$PY" "$HERE/corrected_static.py" geog --static "$E/$M.static.nc" --geog "$MPAS/met_data/WPS_GEOG" --out "$T/geog" ;;
  donor) w=$T/static_donor; [ -e "$w/$M.static.nc" ] && { log "skip donor"; continue; }
         mkdir -p "$w"; link_common "$w"
         ln -sfn "$(readlink -f "$E/preproc/static/$M.grid.nc")" "$w/"; cp "$E/preproc/static/streams.init_atmosphere" "$w/"
         sed -e "s|config_geog_data_path = .*|config_geog_data_path = '$T/geog/'|" -e "s/config_native_gwd_static = true/config_native_gwd_static = false/" \
           "$E/preproc/static/namelist.init_atmosphere" > "$w/namelist.init_atmosphere"
         run_init "$w" ;;
  merge) [ -e "$T/static/$M.static.nc" ] && { log "skip merge"; continue; }
         $LOW "$PY" "$HERE/corrected_static.py" merge --static "$E/$M.static.nc" --geog "$MPAS/met_data/WPS_GEOG" \
           --donor "$T/static_donor/$M.static.nc" --out "$T/static/$M.static.nc" ;;
  init)  [ -e "$T/init/$M.init.nc" ] && { log "skip init"; continue; }
         case_dir init 7 "$T/static/$M.static.nc"; run_init "$T/init" ;;
  sfc)   [ -e "$T/sfc/$M.sfc_update.nc" ] && { log "skip sfc"; continue; }
         case_dir sfc 8 "$T/static/$M.static.nc"; run_init "$T/sfc" ;;
  control) [ -e "$T/control/$M.init.nc" ] && { log "skip control"; continue; }
         case_dir control 7 "$(readlink -f "$E/$M.static.nc")"; run_init "$T/control" ;;
  check) $LOW "$PY" "$HERE/check_inputs.py" --test-dir "$T" --production "$P" --mesh "$M" --out "$T/inputs_check.csv"
         ( cd "$T" && md5sum static/$M.static.nc init/$M.init.nc sfc/$M.sfc_update.nc > inputs.md5 ) ;;
  *) echo "unknown stage $s" >&2; exit 2 ;;
esac; log "stage $s ok"; done
