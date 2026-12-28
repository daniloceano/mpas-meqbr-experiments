#!/usr/bin/env bash
# MEQ-06.10 C2 — inputs of the 60- and 90-rank EXP03 runs (read-only): MD5, namelist, streams, executable, tables.
#   c2_inputs.sh <ref_dir> <production_dir> <out_dir>
R=$1; P=$2; O=$3; M=meqbr_05km_oval_meq02a; mkdir -p $O
md() { find -L "$1" -maxdepth 1 -name 'lbc.2021-1*.nc' -printf '%f\n' | sort | awk -F'[._]' '$2<="2021-12-01"' | xargs -P 8 -I{} sh -c 'echo "{} $(md5sum < '"$1"'/{} | cut -c1-32)"' | sort; }
md "$R" > $O/c2_lbc_ref.txt &
{ grep -hE '^2021-1[0-2]-.*_[0-9]{2} [0-9]+ [0-9a-f]{32}$' $P/manifests/lbc_manifest_2021-1[01].txt | awk '{print "lbc."$1".00.00.nc", $3}' | sort -u; } > $O/c2_lbc_prod.txt
{ echo "file md5_60 md5_90 bytes_60 bytes_90"
for f in $M.init.nc $M.sfc_update.nc; do p=$P/run/$f; [ $f = $M.sfc_update.nc ] && p=$P/preproc/sfc_block1/$f
  echo "$f $(md5sum < $R/$f | cut -c1-32) $(md5sum < $p | cut -c1-32) $(stat -Lc %s $R/$f) $(stat -Lc %s $p)"; done
for f in streams.atmosphere atmosphere_model zeta_wind.txt $(cd $R; ls stream_list.* *.TBL *DATA* 2>/dev/null); do echo "$f $(md5sum < $R/$f | cut -c1-32) $(md5sum < $P/run/$f | cut -c1-32) $(stat -Lc %s $R/$f) $(stat -Lc %s $P/run/$f)"; done; } > $O/c2_files.txt
wait
{ awk 'NR>1{print $1, ($2==$3?"IDENTICAL":"DIFFERENT"), $2, $3}' $O/c2_files.txt
echo "LBC compared: $(join $O/c2_lbc_ref.txt $O/c2_lbc_prod.txt | wc -l) (ref $(wc -l < $O/c2_lbc_ref.txt), prod $(wc -l < $O/c2_lbc_prod.txt)); MD5 identical: $(join $O/c2_lbc_ref.txt $O/c2_lbc_prod.txt | awk '$2==$3' | wc -l)"
echo "namelist diff, spin-up leg (60 -> 90):"; cat $P/records/legs/2021-10_a0/namelist.diff; echo "namelist diff, Nov/2021 leg:"; cat $P/records/legs/2021-11_a0/namelist.diff
echo "streams diff:"; cat $P/records/production_streams.diff; echo "(end)"
echo "executable sha256 now: $(sha256sum < $P/run/atmosphere_model | cut -c1-64); recorded for the 60-rank run: $(grep -h 'atmosphere_model$' ${P%/*}/provenance/run_core_sha256.txt | grep -v init | cut -c1-64)"
echo "log headers:"; for l in $R/log.atmosphere.0000.out $P/records/legs/2021-10_a0/log.atmosphere.0000.out; do head -40 $l | grep -E 'git describe|task count|real precision' | tr -s ' ' | tr '\n' ';'; echo; done; } | tee $O/c2_summary.txt
