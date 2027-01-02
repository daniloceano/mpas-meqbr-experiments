# Data sources and provenance

Every input, where it comes from, how to get it again, and what it can and
cannot support. Machine paths are in `config/paths.local.yaml`; nothing below is
hardcoded in a script.

---

## 1. MPAS simulation output — read in place, never copied

**Location** `runs_root` = `/p1-swell/danilocs/MPAS-Research/runs/meqbr_05km`
for CTL/EXP01/EXP02. EXP03 uses the portable sibling override
`../meqbr_05km_oval_meq02a` declared in `config/experiments.yaml`.
**Structure** `<run_directory>/<period>/history.YYYY-MM-DD_HH.MM.SS.nc`, one
timestep per file, hourly, 143 MB (`meqbr_05km`), 178 MB (`meqbr_05km_buf`) or
192 MB (`meqbr_05km_oval_meq02a`) each.
**Volume** ~700-1000 files per leg; ~500 GB in total across the set.

The authoritative description of the runs is in the simulation repository, not
here: `runs/meqbr_05km/README.md` (what they share),
`runs/meqbr_05km/EXPERIMENTS.md` (what each one is), and each experiment's own
`README.md` (its delta). `config/experiments.yaml` mirrors only what scripts
need; **if the two ever disagree, the run-side documents win.**

Auxiliary files used from the same directories:

| File | Used for |
|---|---|
| `<mesh>.init.nc` | `zgrid` + terrain together (only place both are guaranteed) |
| `<mesh>.sfc_update.nc` | the SST field `init_atmosphere` case 8 produced — audited by `scripts/03_selection/check_sst_forcing.py` |
| `namelist.atmosphere`, `streams.atmosphere` | archived configuration, per leg; verified copies in `config/namelists/` |

The permanent inventory, checksums, source paths and known evidence gaps for
the eight current CTL/EXP01/EXP02/EXP03 cases are recorded in
[`docs/provenance/MEQ-02D-experimental-configurations.md`](provenance/MEQ-02D-experimental-configurations.md).
The archive deliberately excludes the superseded `_BADSST` runs.

EXP04, EXP05 and EXP06 use the same conventional `runs_root`, with one complete
41-day leg for each period. All six legs ended with exit code zero and contain
985 hourly history files plus 41 daily restarts. Their final campaign record,
resource accounting, configuration hashes and SST audit are preserved in
[`docs/provenance/MEQ-02D-EXP04-06-campaign.md`](provenance/MEQ-02D-EXP04-06-campaign.md)
and [`results/provenance/MEQ-02D_EXP04-06/`](../results/provenance/MEQ-02D_EXP04-06/).
The large model outputs remain read in place and are not version controlled.

---

## 2. In-situ LiDAR — primary validation

Neither record has a download script: both were received from their operators.
`scripts/00_setup/link_observations.py` symlinks them from the sibling repository
`mpas-earthsyms2026-analysis`, whose `data/README.md` is the authoritative
description of how each was prepared, and verifies both read back with the
expected shape and period.

### P0 — ground-based LiDAR on the coast

- 2.694107 °S, 42.554807 °W; on land, 1.5 km from the beach
  (Pimenta et al. 2023, doi:10.3390/en16145555; Assireu et al. 2022,
  doi:10.3390/en15072319). Described here as a floating LiDAR until 2027-01-02;
  see MEQ-07.2.
- `data/obs/P0_LIDAR_matrix.mat`, MATLAB v5 struct `L`, 4831 records at 10 min.
- 2021-11-09 → 2021-12-13, fully inside the `2021` analysis window.
- 20 heights, 40-260 m. Heights used: 50, 100, 150, 200, and (240+260)/2 for the
  model's 250 m level.
- **QC**: per-height `avail` (completeness of the 10-min bin) must be ≥ 80 %.
  96 314 QC-passed height-records.
- The met sensor (`temp`/`press`/`humid`) fails after ~140 records and reports
  exact zeros; only the wind channels are read.
- **Time reference: UTC-3** (local time), converted to UTC on reading
  (`obs.EOSOLAR_TO_UTC_H = 3`) since 2027-01-02. The file carries no zone. It was
  read as UTC before, following the operator's communication of 2026-11-13; the
  barometer contradicts that reading. Whether a stamp marks the start or the end
  of its 10-min interval is not verified. See section 7.

### LPI — fixed LiDAR, Porto-Ilha terminal

- 4.8789425 °S, 37.1478801 °W; offshore terminal, ~9 km from the modelled coast.
- `data/obs/LPI_processed.csv.gz`, already UTC, 10 min (converted from the
  operator's `Timestamp (UTC-03)` upstream; see section 7).
- 2022-06-23 → 2025-06-06; only the `2022` window overlaps.
- Heights 10, 26, 50, 100, 150, 200 m. Heights used: 50, 100, 150, 200.
- **QC**: physical range only — there is no availability flag. This asymmetry
  with P0 is real and is carried into the caveats rather than papered over.
- 875 991 QC-passed height-records.

### SODAR P1 (EOSOLAR) — evaluated and excluded

The MFAS/Scintec SODAR at EOSOLAR station P1 (2.724877 °S, 42.575182 °W) was
evaluated on 2026-11-12 and excluded from validation and selection: it falls in
the same MPAS cell as P0 on the CTL and oval meshes, is redundant with P0, and
covers only part of both analysis windows. See
[`DEC-MEQ-003`](../research/MEQ-03-selection-decision.md#registro-de-decisão-dec-meq-003).
No SODAR data are linked into this repository.

Time reference: **UTC-3, same clock as P0** — no zone is declared in
`P1_SODAR.mat` or in the operator's notebook, but the 100 m speed is in step
with P0 (10-min lag scan peaks at 0 min in each of four sub-periods), and the P0
file is in UTC-3 (section 7). Converted to UTC on reading since 2027-01-02. Whether a stamp marks the start or the
end of its 10-min interval is not verified. Overlap with P0: 2021-11-10 →
2021-12-13 (771 simultaneous hours at 100 m), checked by
`scripts/06_audit/verify_sodar_p0_overlap.py`; see section 7.

---

## 3. INMET automatic stations — primary surface validation

**Why NOAA ISD and not INMET directly.** INMET's own endpoints
(`apitempo.inmet.gov.br`, `portal.inmet.gov.br`) resolve in DNS but the TCP
connection is reset from this host, while other outbound HTTPS works normally
(`www.google.com`, `raw.githubusercontent.com`, `www.ncei.noaa.gov` all return
200). The Brazilian INMET automatic network and the airport reports are
archived internationally in NOAA's Integrated Surface Database, which is
reachable, so that is the access route used. Station ids beginning `817`/`818`
are the INMET automatic stations (on the GTS since 2016-07-04); `822`-`825` are
the older synoptic/airport series.

**Fetch** `scripts/01_extract/fetch_isd_stations.py`
**Inventory** `https://www.ncei.noaa.gov/pub/data/noaa/isd-history.csv`
**Data** `https://www.ncei.noaa.gov/data/global-hourly/access/{year}/{station}.csv`
**Provenance** `data/metadata/isd_download.json`
**Coverage table** `results/tables/isd_station_coverage.csv`

The candidate list in `config/sites.yaml` was built by filtering the ISD
inventory to the mesh region and near-coastal latitudes, then probing every
station for data in both 2021 and 2022 (verified 2026-09-02). Stations with
fewer than 200 hours inside a window are dropped at fetch time; 8 survive with
usable coverage, reporting between 7 and 24 hours per day.

The `WND` field is decoded as `direction, dir-quality, type, speed×10,
speed-quality`; ISD quality codes 2/3/6/7 (values the archive's own checks
rejected) are dropped, and multiple reports in one hour are averaged.

**Evidence boundary:** these 10 m land anemometers are primary for the coastal
surface circulation, not offshore hub-height resource. Airport/synoptic records
are supplementary and are never pooled with INMET.

---

## 4. ERA5 for the simulation periods — downloaded here

**Why it had to be downloaded:** the local ERA5 archive (section 5) stops at
2020 and covers neither simulated period.

**Script** `scripts/01_extract/download_era5_periods.py` (cdsapi,
`~/.cdsapirc`)
**Product** `reanalysis-era5-single-levels`
**Variables** `10m_u/v_component_of_wind`, `100m_u/v_component_of_wind`
**Area** 5 / −52 / −10 / −32 (N/W/S/E)
**Cadence** hourly
**Windows** 2021-10-21 → 2021-12-01, 2022-09-21 → 2022-11-01 (full integration
windows, spin-up included)
**Output** `data/era5/era5_wind_<period>.nc` (~113 MB each)
**Provenance** `data/metadata/era5_<period>_download.json` — request, MD5, date

The CDS expands year × month × day, so each file contains a few days outside the
requested window; downstream code trims on the analysis window rather than
assuming.

**Single months for MEQ-07.1** (authorised and downloaded on 2027-01-01):
2022-01 to 2022-08 and 2022-12 to 2023-06, 15 files `data/era5/era5_wind_YYYY-MM.nc`
(28-32 MB each, 460 MB in total), on Swell only, never in git. Same product,
variables, area and grid as the two files above, one request per calendar month
(`download_era5_periods.py --month`, driven by
`scripts/08_site_validation/download_missing_era5.sh`). Together with the 2021
and 2022 files they cover 2021-11-01 00 to 2023-06-30 23 UTC without gaps
(14,568 hours). All are final ERA5 (`expver` 0001), no ERA5T. Request, date, size
and MD5 of each file: `results/provenance/MEQ-07.1/era5_downloads.json`;
integrity check: `era5_months_check.csv` in the same folder.

ERA5's 100 m wind is used at the LiDAR sites — it is ERA5's own hub-height
diagnostic, so no shear extrapolation is imposed on either side of the
comparison. Interpolation to a site is **bilinear**: at 0.25° the nearest grid
point can be 15 km away and, near a coastline, on the wrong side of the land-sea
contrast.

---

## 5. ERA5 1990-2020 archive — read in place

**Location** `/p1-sto-swell/danilocs/ERA5_surface_wind_data_Brazil`
**Contents** 365 monthly files, hourly, 0.25°, `u10`, `v10`, `u100`, `v100`,
box 10 °N-38 °S, 79-29 °W, ~89 GB total. Converted from GRIB by cfgrib in
March 2025 (see each file's `history` attribute).

**Seven months are absent** from the archive (372 expected, 365 present):
2003-08, 2003-09, 2013-10, 2014-07, 2017-03, 2019-01, 2020-05. The scripts skip
missing files silently rather than failing, and the number of years actually
used is recorded in every output — so the October distribution rests on 30 years
and the November one on 31, and
`results/tables/era5_month_representativeness.csv` states which. The gaps are
scattered and small enough not to bias a 30-year distribution, but they are why
the two site-months have different sample sizes.

Used for exactly two things, both in `scripts/04_era5/climatological_context.py`:

1. **Representativeness** — the 1990-2020 distribution of monthly-mean 100 m wind
   at each site for the simulated calendar month, against which the simulated
   month is ranked. ERA5 against ERA5, so unaffected by ERA5's own site bias
   (given that the bias is stationary — see `SCIENTIFIC_NOTES.md`, Assumptions).
2. **Baseline resource** — the climatological mean 100 m wind and WPD map that an
   MPAS-based product would be proposed as an improvement on
   (`results/fields/era5_climatology_map.nc`).

---

## 6. What is generated, and what is version controlled

| Path | Contents | In git? |
|---|---|---|
| `data/metadata/*.json` | download provenance | **yes** |
| `results/tables/*.csv`, `*.md` | every metric and decision table | **yes** — small, and the record of what was decided |
| `data/era5/`, `data/stations/`, `data/obs/` | downloaded or linked inputs | no |
| `results/site_timeseries/`, `results/fields/` | extraction caches | no — regenerate |
| `results/logs/` | pipeline logs | no |
| `figures/` | all figures and animations | no — regenerate |

Nothing large or regenerable is committed. Every figure carries a footer naming
the script, the window and the processing choices that produced it, so a figure
found loose in a slide deck can still be traced back.

---

## 7. Time reference by source

Audited 2026-11-13 (read-only; Swell files read in place, nothing modified). The
pipeline holds every timestamp as a **naive UTC** value: no reader attaches a
time zone, and `io.validate_time_index` (`src/mpas_meqbr/io.py:44-45`) converts
any tz-aware index to UTC before dropping the zone. Hourly pairing therefore
assumes that every source below is UTC once its reader returns.

| Source | Time reference | Evidence | Status |
|---|---|---|---|
| MPAS histories (all experiments) | UTC | `xtime` is "Model valid time" with no zone; the model clock starts from the ERA5 analysis it was initialised from (EXP03/2021 record `MEQ-02B_execution_record.txt`: `era5_records=165;interval=6h;start=2021-10-21T00Z`; ungrib intermediates `ERA5:2021-10-21_00`), and `config_start_time = '2021-10-21_00:00:00'` / `'2022-09-21_00:00:00'` in `config/namelists/*/namelist.atmosphere`. | confirmed by construction |
| `config/experiments.yaml` windows | UTC | `analysis_start`, `integration_start` etc. carry no zone label, but match the MPAS history file names and the namelist start times above, and the expected record counts (721 / 745 hourly) assume the model clock. `docs/provenance/MEQ-02D-experimental-configurations.md` states "Todos os horários desta seção são UTC". | confirmed by consistency; the file itself does not say "UTC" |
| ERA5 periods and single months (`data/era5/era5_wind_<period>.nc`, `era5_wind_YYYY-MM.nc`) and site series | UTC | `valid_time:units = "seconds since 1970-01-01"` with no zone (CF default UTC); ERA5 is distributed in UTC by ECMWF. Read without conversion (`src/mpas_meqbr/era5.py:92`). | confirmed |
| ERA5 1990-2020 archive | UTC (assumed) | Same product family; files were not opened in this audit. Used for monthly statistics, where an hour-level offset is immaterial, except the local-hour ERA5 layer in `scripts/05_exploration/export_interactive_layers.py`, which applies UTC-3 to UTC input. | not verified |
| LPI fixed LiDAR (`LPI_processed.csv.gz`) | UTC | Raw workbook column `Timestamp (UTC-03)`; converted by `+3 h` in the sibling repo, `scripts/exploratory/preprocess_lpi_lidar.py:114` (`df["time"] = pd.to_datetime(df["time_local"]) + pd.Timedelta(hours=3)`), documented in its `data/README.md:63-64`. Read here without conversion (`src/mpas_meqbr/obs.py:78-84`). A lag check against ERA5 100 m at the site (Oct 2022) peaks at 0 h shift (r = 0.847; +1 h: 0.846; −1 h: 0.789). | confirmed |
| P0 LiDAR (`P0_LIDAR_matrix.mat`) | **UTC-3 in the file**; UTC after reading (+3 h) | Barometer against the EXP03 surface pressure (UTC): r peaks at +3.0 h (0.955; 0.433 at 0 h), one day of valid records. In step with the P1 SODAR. No zone field in struct `L`. Contradicts the operator's communication of 2026-11-13 (UTC). | established by MEQ-07.2; operator to be asked again |
| P1 LiDAR (`P1_LIDAR_matrix.mat`) | **UTC-3 in the file**; UTC after reading (+3 h) | Barometer against EXP03: r peaks at +3.0 h (0.928; 0.385 at 0 h). Semidiurnal pressure maximum (52 days) at 9.4 h solar if the file is UTC-3, at 6.4 h if it is UTC; five ISD stations with known UTC give 9.5-10.5 h. Warmest hour 12 and coolest 5 in the file clock. | established by MEQ-07.2 |
| SODAR P1 (`P1_SODAR.mat`) | **UTC-3 in the file**; UTC after reading (+3 h) | No barometer. 10-min lag scan of the 100 m speed (variations shorter than 12 h) against P0, 2021-11-10 to 2021-12-13: peak at 0 min in each of four sub-periods (r 0.63-0.73); at +/-3 h r is negative. After that date: the nocturnal shear collapses at 7.0-8.3 h of the file clock in all five quarters, i.e. 1-2 h after sunrise if UTC-3, before sunrise if UTC (`clock_shear.csv`). | established by MEQ-07.2 |
| INMET / airport stations (NOAA ISD `global-hourly`) | UTC | ISD `DATE` is UTC per the NCEI ISD format documentation; parsed without conversion (`src/mpas_meqbr/obs.py:208`). | documented by the provider; not cross-checked against data here |

**Local time in the code.** Only diurnal-cycle composites and their phase
metric shift to local time, always as a fixed UTC-3 applied to UTC input:
`src/mpas_meqbr/fields.py:40` (`TZ_OFFSET_HOURS = -3`),
`src/mpas_meqbr/metrics.py:205-209`, `scripts/02_validation/plot_diurnal_cycle.py`,
`scripts/06_audit/audit_exp06_sst.py`, `scripts/06_audit/compare_corrected_lidar.py`
and the animation/cross-section scripts in `scripts/05_exploration/`. These shifts
are applied to observation and model alike after pairing; they do not move the
pairing itself.

**P0 and P1 note — the files are in UTC-3 (MEQ-07.2, 2027-01-02).** Evidence in
the table above and in `results/resource_maps/meq07_2/clock_tide.csv` and
`clock_lags.csv` and `clock_shear.csv`, made by `scripts/09_resource_maps/clock_audit.py`. The readers
now add 3 h. `MEQ_EOSOLAR_TO_UTC_H=0` reproduces the earlier results: the MEQ-03
and MEQ-04.3 tables come back to within 5e-6. This replaces the reading adopted on
2026-11-13 from the operator's communication, which should be raised again with
the operator.

*Earlier assessment (2026-11-13, before the confirmation).* The P0 time zone
cannot be established from the file or its provenance. A read-only lag check (hourly P0 at 100 m with the same QC
and centred binning as the pipeline, against the ERA5 100 m site series,
2021-11-09 → 2021-12-01, n ≈ 505, P0 timestamps shifted by −6 … +6 h) peaks at
**+2 h** (r = 0.546; 0 h: 0.531; +3 h: 0.531; 24 h high-passed: 0.189 at +2 h,
0.145 at 0 h, 0.167 at +3 h). The same check recovers 0 h at LPI. A positive
peak is the direction expected if P0 were stored in UTC-3 and read as UTC, but
the P0 correlation is weak and the peak broad, and ERA5 phase errors at this
site are not known, so this is an indication, not a determination. The pipeline
continues to read P0 as UTC; resolving it requires the instrument operator's
metadata. If P0 were UTC-3, every P0 pair would be offset by 3 h.
