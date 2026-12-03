# Proposed Open-Source Studies Series

This document lists open-source studies planned around the shared reproducibility protocol and BRIK64 open methodology described in [`README.md`](README.md) and [`TEMPLATE.md`](TEMPLATE.md).

> **Honest status:** None of the studies below have published empirical measurements yet. Study 1 (`silent-errors-ai-science`) is at `protocol draft — no measurements` (`0.1.0-draft`). Studies 2–6 are `proposed`. Logic entries are explicitly labelled as **`DRAFT`** (implemented `.pcd` on `brik64-logic` `main` `af2a36be`) or **`PLANNED`** (catalog slot only; no `.pcd` in `domains/` yet).

---

## Summary Table

| # | Study Title | Public Data Source | BRIK64 Logics (`DRAFT` vs `PLANNED`) | Status |
| --- | --- | --- | --- | --- |
| 1 | [Silent Errors in AI-Written Exoplanet Transit Pipelines (TESS Photometry)](#1-silent-errors-in-ai-written-exoplanet-transit-pipelines-tess-photometry) | NASA TESS PDCSAP/SAP public light curves via MAST (expired exclusive access; pin TBD) | `DRAFT`: `science/laboratory/window_accept` *(conceptual mapping, not wired)*<br>`PLANNED`: `bls_box`, `median_window`, `boxcar_sum` | `protocol draft — no measurements` |
| 2 | [Silent Errors in AI-Written Variable-Star Period-Finding Pipelines](#2-silent-errors-in-ai-written-variable-star-period-finding-pipelines) | NASA Kepler/K2 or TESS public light curves via MAST (expired exclusive access; pin TBD) | `DRAFT`: `science/laboratory/window_accept`<br>`PLANNED`: `lomb_scargle_table`, `periodogram_f64`, `pdm_bins_q` | `proposed` |
| 3 | [Silent Errors in AI-Written Analytical Chemistry Calibration and Blank-Correction Scripts](#3-silent-errors-in-ai-written-analytical-chemistry-calibration-and-blank-correction-scripts) | Public analytical-chemistry calibration datasets and synthetic reference standards (pin TBD) | `DRAFT`: `science/laboratory/blank_subtract`, `science/laboratory/tare_net`, `science/laboratory/window_accept`<br>`PLANNED`: `ols_slope_q`, `two_point_calib_q`, `recovery_percent_q` | `proposed` |
| 4 | [Silent Errors in AI-Written Microplate Assay Layout and Quality-Control Pipelines](#4-silent-errors-in-ai-written-microplate-assay-layout-and-quality-control-pipelines) | Public open-access microplate assay tables (e.g., Zenodo / BioStudies; pin TBD) + synthetic fault-injected plates | `DRAFT`: `science/laboratory/plate_rc_index`, `science/laboratory/blank_subtract`, `science/laboratory/window_accept`<br>`PLANNED`: `shewhart_band_q`, `mean_q`, `variance_q` | `proposed` |
| 5 | [Silent Errors in AI-Written Environmental Time-Series Filtering Scripts](#5-silent-errors-in-ai-written-environmental-time-series-filtering-scripts) | Public USGS Water Data streamflow series or NOAA NCEI public station series (pin TBD) | `DRAFT`: `science/laboratory/window_accept`<br>`PLANNED`: `median_window`, `boxcar_sum`, `fir_q`, `ema_q` | `proposed` |
| 6 | [Silent Errors in AI-Written Summary-Statistics and Correlation Audits on Open Tabular Data](#6-silent-errors-in-ai-written-summary-statistics-and-correlation-audits-on-open-tabular-data) | Public open tabular benchmarks (e.g., Zenodo / UCI open datasets; pin TBD) + deterministic synthetic controls | `DRAFT`: `science/laboratory/window_accept`<br>`PLANNED`: `mean_q`, `variance_q`, `pearson_isqrt`, `ols_slope_q` | `proposed` |

---

## Study Details

### 1. Silent Errors in AI-Written Exoplanet Transit Pipelines (TESS Photometry)

- **Status:** `protocol draft — no measurements` (this repository, `0.1.0-draft`, `protocol_only_no_measurements`).
- **Research question:** How often do AI-generated transit-photometry scripts exit cleanly yet return scientifically wrong periods, fractional depths, or detection flags on public TESS light curves, and how much does an ordinary open-source quality gate (Gate G) reduce the rate of silently wrong results that would be trusted?
- **Data source:** Public NASA TESS PDCSAP (primary) and SAP (sensitivity) light curves archived at MAST whose exclusive-access periods have expired, paired with confirmed-planet archive snapshots and signal-destroyed controls. Exact target list and tolerances are `TBD` until pre-run freeze.
- **BRIK64 logics:**
  - `DRAFT` (existing, conceptual mapping — not yet wired into `silent_errors_tess`): `science/laboratory/window_accept` (closed-interval acceptance gate for tolerance bounds such as $\tau_P$ / $\tau_\delta$).
  - `PLANNED` (catalog slots, no `.pcd` implemented yet): `signal-processing/periodograms-and-timing/spectral-periodograms/bls_box`, `signal-processing/digital-filters/smoothing-and-moving-window/median_window`, `boxcar_sum`.

### 2. Silent Errors in AI-Written Variable-Star Period-Finding Pipelines

- **Status:** `proposed` (no repository, harness, or measurements yet).
- **Research question:** How often do AI-written periodogram scripts for unevenly sampled light curves return harmonic aliases, window-function artefacts, or false periodicities on non-variable controls, and how effectively do synthetic sinusoid property checks and shuffled controls catch them?
- **Data source:** Public NASA Kepler/K2 or TESS light curves archived at MAST (expired exclusive access only) paired with published variable-star reference catalogues and shuffled controls. Exact archive pin is `TBD` at pre-run freeze.
- **BRIK64 logics:**
  - `DRAFT` (existing): `science/laboratory/window_accept`.
  - `PLANNED` (catalog slots, no `.pcd` implemented yet): `signal-processing/periodograms-and-timing/spectral-periodograms/lomb_scargle_table`, `periodogram_f64`, `pdm_bins_q`.

### 3. Silent Errors in AI-Written Analytical Chemistry Calibration and Blank-Correction Scripts

- **Status:** `proposed` (no repository, harness, or measurements yet).
- **Research question:** How often do AI-written bench-assay processing scripts silently misapply blank subtraction, tare net-mass subtraction, unit conversions, linear calibration slopes, or spike-recovery bounds, and how much does a pre-registered calibration-and-control gate reduce silent errors?
- **Data source:** Publicly archived analytical-chemistry calibration and recovery datasets (exact public repository pin `TBD` at pre-run freeze) paired with deterministic synthetic calibration standards.
- **BRIK64 logics:**
  - `DRAFT` (existing): `science/laboratory/blank_subtract`, `science/laboratory/tare_net`, `science/laboratory/window_accept`.
  - `PLANNED` (catalog slots, no `.pcd` implemented yet): `science/laboratory/calibration/ols_slope_q`, `two_point_calib_q`, `recovery_percent_q`.

### 4. Silent Errors in AI-Written Microplate Assay Layout and Quality-Control Pipelines

- **Status:** `proposed` (no repository, harness, or measurements yet).
- **Research question:** How often do AI-written 96-well or 384-well plate-reader analysis scripts silently transpose row/column well indexing, misalign blanks, or miss out-of-control QC drift without failing execution?
- **Data source:** Public open-access microplate assay tables (e.g., Zenodo or BioStudies open datasets; exact dataset pin `TBD` at pre-run freeze) plus synthetic fault-injected plate maps.
- **BRIK64 logics:**
  - `DRAFT` (existing): `science/laboratory/plate_rc_index`, `science/laboratory/blank_subtract`, `science/laboratory/window_accept`.
  - `PLANNED` (catalog slots, no `.pcd` implemented yet): `science/laboratory/quality-control/shewhart_band_q`, `mean_q`, `variance_q`.

### 5. Silent Errors in AI-Written Environmental Time-Series Filtering Scripts

- **Status:** `proposed` (no repository, harness, or measurements yet).
- **Research question:** How often do AI-written smoothing, moving-window, and detrending scripts silently introduce phase lag, boundary distortion, or missing-value (`NaN` to `0`) corruption on environmental sensor time series, and how effectively do synthetic impulse/step property tests catch those faults?
- **Data source:** Public USGS Water Data streamflow time series or NOAA NCEI public station observations (exact station list and retrieval date `TBD` at pre-run freeze) plus synthetic reference signals.
- **BRIK64 logics:**
  - `DRAFT` (existing): `science/laboratory/window_accept`.
  - `PLANNED` (catalog slots, no `.pcd` implemented yet): `signal-processing/digital-filters/smoothing-and-moving-window/median_window`, `boxcar_sum`, `fir_q`, `ema_q`.

### 6. Silent Errors in AI-Written Summary-Statistics and Correlation Audits on Open Tabular Data

- **Status:** `proposed` (no repository, harness, or measurements yet).
- **Research question:** How often do AI-written exploratory analysis scripts silently miscompute sample vs. population variance, mishandle missing-value pairwise deletion, or report spurious correlations on shuffled null tables?
- **Data source:** Public open tabular datasets (e.g., Zenodo or UCI public benchmarks; exact dataset pin `TBD` at pre-run freeze) paired with deterministic synthetic reference tables and permutation controls.
- **BRIK64 logics:**
  - `DRAFT` (existing): `science/laboratory/window_accept`.
  - `PLANNED` (catalog slots, no `.pcd` implemented yet): `mean_q`, `variance_q`, `pearson_isqrt`, `science/laboratory/calibration/ols_slope_q`.

---

## Notes on Shared Methodology

- Every study in this series follows the repository structure, pre-run freeze checklist, SHA-256 input/logic pinning, and peer-review verification workflow in [`TEMPLATE.md`](TEMPLATE.md).
- `brik64/skills` is a declared dependency across the series, though no `SKILL.md` files exist on `brik64/skills` `main` yet.
- No study in this series claims results before empirical runs and pinned verification artefacts are deposited in its repository.
