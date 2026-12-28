set -u; P=/p1-swell/danilocs/MPAS-Research/runs/meqbr_05km_oval_meq02a/meq06_production; cd $P
pgrep -f 'production.sh|atmosphere_model$' && { echo BUSY; exit 1; }
Q=run/_partial_after_restart_2022-10-16_crash_20261211; mkdir -p $Q
for h in 01 02 03 04 05; do mv run/history.2022-10-16_$h.00.00.nc $Q/; done
cp -p run/log.atmosphere.0000.out run/mpas.out run/restart_timestamp $Q/
[ -d records/legs/2022-10_a0 ] && mv records/legs/2022-10_a0 records/legs/2022-10_a0_interrupted_shutdown
cat > records/shutdown_20261211.txt <<EON
Swell shut down ~2026-12-11T19:58Z (log.atmosphere last write 19:58:08Z; reboot, uptime 6 min at 20:25Z).
Leg 2022-10 attempt 0 (started 2026-12-11T01:27:10Z) interrupted at simulated 2022-10-16_05.
Last complete restart: restart.2022-10-16_00.00.00.nc (2284781648 B, 296 vars, readable, xtime 2022-10-16_00).
History 2022-10-16_01..05 (written after that restart) moved, not deleted, to run/$(basename $Q)/ with the log/mpas.out.
Leg records of the interrupted attempt: records/legs/2022-10_a0_interrupted_shutdown/.
ERA5 (2473/2473) and LBC manifests (21/21 PRONTO) were complete before the shutdown.
Resumed $(date -u +%FT%TZ) with the same production.sh (continues from last restart). Pre-resume load: $(cut -d' ' -f1-3 /proc/loadavg)
EON
nohup ./production.sh >> logs/production.log 2>&1 < /dev/null &
sleep 90; tail -3 logs/production.log; pgrep -fc 'atmosphere_model$'; cat records/legs/2022-10_a0/namelist.diff
