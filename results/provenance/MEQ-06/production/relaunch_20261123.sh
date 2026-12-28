set -u; P=/p1-swell/danilocs/MPAS-Research/runs/meqbr_05km_oval_meq02a/meq06_production; cd $P
pgrep -f 'production.sh|atmosphere_model$' && { echo BUSY; exit 1; }
cp production.sh records/production.sh.v1_bug_stdin; mv production.sh.new production.sh; chmod +x production.sh
echo "2021-10 leg real wall: start 2026-11-22T13:14:47Z, last history/log 2026-11-23T01:49:26Z (driver noticed at 07:14:47 due to 6 h polling)" > records/legs/2021-10_a0/real_wall_note.txt
echo "[$(date -u +%FT%TZ)] NOTE: previous 'REACHED' line was false (mpiexec consumed stdin); relaunching fixed driver. load=$(cut -d' ' -f1-3 /proc/loadavg)" >> logs/production.log
nohup ./production.sh >> logs/production.log 2>&1 < /dev/null &
sleep 60; tail -4 logs/production.log; pgrep -fc 'atmosphere_model$'; cat records/legs/2021-11_a0/namelist.diff
