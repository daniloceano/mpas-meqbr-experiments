# MEQ-06.5 / MEQ-06.6 — provenance records

Small text records copied from Swell (`runs/meqbr_05km_oval_meq02a/meq06_production/` and
`meq06_restart_test/`). No NetCDF is versioned; large files stay on Swell.

## MEQ-06.5 — block 1 preprocessing (2021-10-21 → 2023-07-01)
- Model: MPAS-Research `6754c6f4`; executable SHA256 `ab5e4113…`; init_atmosphere configuration of EXP03 (`run_preproc_2022.sh`, 60 ranks, `part.60`), via `scripts/preproc_prod.sh` (namelist/streams emitters copied verbatim).
- Partition for production: `graph.info.part.90`, MD5 `c7f544ee01f011b95927463c1ac9359c` (`partition_md5.txt`).
- OISST v2.1 + coastal land fill: `oisst_converter_sha256.txt`; 619 daily SST intermediates (7.2 GB, not in the 455 GB estimate).
- `sfc_update` block 1: 619 records, 510 070 700 B, MD5 `c65e410fdb20846307e1037f0f403a62`, case 8 in 150 s (`preproc_sfc_block1.log`).
- SST gate (`sst_gate_block1.log`): **PASS** — 0 ocean cells at 273.15 K in all 619 records (ocean 298.00–304.09 K) and in `init.nc` (297.72–304.98 K).
- `init.nc` 2021-10-21: MD5 `f0270edd…`; differs from the EXP03 file (`5654ac21…`) only in global attributes `config_stop_time`, `file_id`, `parent_id` (132/132 variables bit-identical); the new file is used. Same for the first LBC.
- ERA5: month-batched sequential CDS requests (`scripts/era5_block1_monthly.py`, `era5_monthly_requests.json`), split per time with `grib_copy`, unchanged `era5_to_intermediate.py`; intermediates verified MD5-identical to the shared EXP03 ones at 2021-10-21_00, 10-25_12, 10-31_18. CDS key was switched to another account key from the project key list (key value never recorded).
- LBC: monthly, incremental, `manifests/lbc_manifest_AAAA-MM.txt` (window up to 00 UTC of day 1 of next month, inclusive; status PRONTO/FALHA). All months use the 2021-10-21 `init.nc`.

## MEQ-06.6 — restart test (90 processes, P90C)
- `restart_test/`: C = 2 days continuous; R1 = day 1; R2 = restart from `restart.2021-10-22_00` + day 2. Namelist diffs only in start/duration/do_restart.
- Result (`restart_comparison.txt`): **IDENTICAL bit for bit** — 49 hourly histories × 34 variables, restart at 2021-10-23 00 × 296 variables. (R2 writes no history at the restart instant; hour 10-22 00 is compared via R1.)
- Wall: C 7874 s (48 h → ~21.9 simulated days per machine-day); R1 3806 s + R2 4115 s.

## Limits
- SST gate used `sst_gate_files.py`, a wrapper applying the `check_sst_forcing.py` criterion to all records of the raw forcing files (the stock script expects experiment legs).
- ERA5 batched by month (not per time as in EXP03); identity verified on 3 sampled timestamps.

## MEQ-06.7 — production to decision point 1 (`production/`)
- 2021-10-21 00 → 2023-07-01 00 (618 simulated days), EXP03 physics unchanged, 90 processes, P90C, `part.90`, hourly output, daily restart. Finished 2026-12-24 05:43Z at the mandatory stop; nothing was run beyond it.
- `production.log`: driver log. `legs/`: per-leg namelist diff, MD5s, wall time and the last 150 lines of the model logs. `monthly_throughput.csv`: 19.7 simulated days per machine-day on average (13.7 in Jul/2022 to 22.0 in Apr/2023); the spread was not diagnosed.
- Incidents: (1) 2026-11-23, the driver stopped after the spin-up (`mpiexec` consumed the leg list from stdin; ~5.5 h idle; fixed; the first `REACHED` line of the log is false); (2) 2026-12-11 ~19:58Z, Swell shut down; resumed 20:25Z from restart 2022-10-16 00 (`shutdown_20261211.txt`, `resume_20261211.sh`).
- The log lines of attempt 0 of 2022-10 appear twice (before and after the shutdown); `legs/2022-10_a0_interrupted_shutdown` holds the first.
- LBC: 2021-10 and 2021-11 made with 60 processes, 2021-12 onwards with 20 (`lbc_case9_np20_change.txt`).
- `test_60x90/`: 60 × 90 comparison, Nov/2021.
- `history_series_check.txt`, `.tsv`: integrity check of the whole hourly series (`check_history_series.py`). Result: 14833/14833 files read, 34 variables each, internal time correct, no non-finite values in the five fields read (u10, v10, t2m, surface pressure, ocean SST); the other variables were not scanned. The five hours computed twice around the 2026-12-11 shutdown (2022-10-16 01-05) are bit-identical in all 34 variables. The 0 K `t2m` minimum is the initial instant only (2021-10-21 00), where surface diagnostics are not computed yet, as in EXP03.
- Retention: 595 restarts listed in `restarts_deletable_pending_authorization.txt`; none deleted.

## MEQ-06.9 — continuation decision and block 2 preprocessing (`block2/`)
- Period 2023-07-01 00 → 2023-12-01 00 UTC (`DEC-MEQ-007`). Same scripts, configuration and MPAS commit as block 1; the block 2 scripts are copies with only period, names and overwrite protection changed.
- Starting restart: `run/restart.2023-07-01_00.00.00.nc`, 2 284 781 648 B, MD5 `f5e699504baa15bff830eda888bb86b5`, 296 variables read, all finite. **Must never be deleted.**
- OISST: 154/154 days, 0 preliminary; the 2023-07-01 intermediate is byte-identical to block 1.
- `sfc_update`: new file `preproc/sfc_blocks1_2/` (2021-10-21 → 2023-12-01, 772 records, 636 113 936 B, MD5 `31e536c5595d7dcdb2215841d398e0c8`, case 8 in 193 s). SST gate **PASS** (`sst_gate_blocks1_2.log`). All 619 records shared with block 1 are identical (`sfc_blocks1_2_vs_block1.txt`); the block 1 file is untouched.
- ERA5 (613 times) and the monthly LBC (2023-07 to 2023-11) were still in progress when this was written.
- 60 × 90 test, bias and time evolution: `production/test_60x90/compare_60x90_bias_summary.txt` (`production/compare_60x90_bias.py`).

## MEQ-06.10 — block 2 production (`block2/`)
- Driver `production_block2.sh` (on Swell: `meq06_production/block2/production.sh`), launched 2026-12-28T20:16:49Z, detached; log `logs/production_block2.log`. Same configuration as block 1; the `sfc_update` link in `run/` now points to `preproc/sfc_blocks1_2/`.
- Failure of 2026-11-23: `mpiexec` inherited the driver's stdin and consumed the list of legs, so the loop ended after the first leg and a false "REACHED" was logged. Fixed on 2026-11-23 (`< /dev/null`); in block 2 the list is also read on a separate descriptor and the final message requires the end restart to exist. Tested in a sandbox with a fake model that drains stdin and fails once.
- `check24.py`: run by the driver after the first 24 simulated hours (invalid values stop the model; wind continuity is reported).

### 60 x 90 check (`block2/check_60x90/`, read-only, 2026-12-28)
- **C1** (`c1_divergence_summary.txt`): identical at 2021-10-21 00; domain RMS of the 100 m speed difference 0.009 (1 h), 0.030 (3 h), 0.093 (6 h), 0.25 (12 h), 0.83 (24 h), 1.09 m/s (48 h), then 0.71-0.93 m/s per day with no growth to 11-01. No output missing.
- **C2** (`c2_summary.txt`, `c2_values.txt`): executable, streams and tables identical (MD5). Namelists differ only in start, duration and restart flag. init, sfc_update and LBC have different MD5 but equal values; the only exception is the `Time` coordinate of 121 of the 165 LBC files (different reference time, since LBC were generated per month).
- **C3** (`c3_scores_*.csv`, `c3_paired_*.csv`; MEQ-03 method; the published EXP03 scores are reproduced):
  P0, Nov/2021, 100 m, n=507: bias -0.900 / -0.906, RMSE 1.946 / 1.927, r 0.457 / 0.474 m/s (60 / 90 ranks); paired difference not detectable. The RMSE difference (0.019) is about 1/4 of the EXP03 margin over EXP01 and EXP04 (0.08, not detectable in MEQ-03) and as large as the EXP02 advantage over EXP03 (0.022).
  LPI has no observations in Nov/2021. Complement, Oct/2022, 100 m, n=740: the continuous production has RMSE 1.755 against 1.861 of the selection run (paired difference detectable). This is **not** a rank test: the production started a year earlier (2021-10-21) than the short selection run.
- These results do not change `DEC-MEQ-001`. The numerical-chaos explanation remains a hypothesis: it is consistent with C1 and C2, not proven.
