# Silent-Errors TESS Protocol Code

**Author:** Carlos J. Perez — N Research Lab (ORCID: [0009-0002-7119-1812](https://orcid.org/0009-0002-7119-1812))
**Correspondence:** [contact email — private, added at submission]

*This document reports no measurements. All numeric defaults listed below as placeholders exist solely so the offline harness can execute synthetic dry runs prior to pre-run registration.*

## Overview

The `silent_errors_tess` Python package implements the methods protocol described in `paper/PAPER-DRAFT.md` and the companion methods proposal in `proposal/`. It is pure open-source science tooling built on NumPy, SciPy, Astropy, Lightkurve, and pytest.

### Module Map

| Module | Protocol Role |
| --- | --- |
| `silent_errors_tess/config.py` & `protocol_defaults.json` | Offline configuration loader for pinned targets, controls, tolerances, reference grid, synthetic box, and `EnvironmentPin`. Includes `freeze_tolerances_from_calibration`. |
| `silent_errors_tess/data.py` | Thin interface for downloading public TESS light curves from MAST via Lightkurve (lazy-imported and network-gated behind `allow_network=True`), exclusive-access check, SHA-256 recording, offline `.npz` cache, and shuffled / sign-inverted control constructors. |
| `silent_errors_tess/reference.py` | Human-written reference pipeline: non-finite drop, quality mask, time sort, median normalisation, transit-preserving Savitzky-Golay flattening, Astropy `BoxLeastSquares` search, and Kovács–Zucker–Mazeh SDE detection flag. |
| `silent_errors_tess/scoring.py` | Outcome taxonomy (`pass`, `silent_error`, `run_failure`, `timeout`, `incomplete_output`, `invalid_analysis`), alias rule on `{1/2, 1, 2}` (`strict` or `harmonic_set`), catalogue-uncertainty tolerance widening, recoverable set `R`, primary contrast `delta_R`, withheld fraction `f_withheld`, gate sensitivity / false-rejection, depth error, control false-positive rates, Clopper–Pearson intervals, and re-run agreement (`rho`). |
| `silent_errors_tess/injection.py` | Exact noiseless or noisy box-transit generator and controlled silent-error injectors applied to the reference pipeline (detrending window distortion, depth unit scaling, `2P` and `P/2` aliases, unnormalised flux, NaN-to-zero bug, time-order scramble, detection-threshold always-true / always-false, and hard-coded period). |
| `silent_errors_tess/checks.py` | Checked arm (Gate G): unit checks, noiseless synthetic box property checks (including BLS power offset invariant), calibration-only known-answer checks (with a leakage guard rejecting `held_out` targets), control checks, and human / second-model `ReviewRecord` rubric gate. A pipeline is marked `validated` only when every required check passes. |
| `silent_errors_tess/runner.py` | Subprocess candidate runner with wall-clock timeout, socket-level network blocking when `disable_network=True`, schema verification, and full Arm U vs Arm C evaluation with optional re-run agreement pass. |
| `silent_errors_tess/report.py` | Deterministic JSON and Markdown report writer containing the `EnvironmentPin`, input checksums, counts `(k, n)` before rates, and `"not run"` / `"undefined"` for zero-denominator cells. |
| `silent_errors_tess/cli.py` & `__main__.py` | Command-line interface `python -m silent_errors_tess` with subcommands `fetch`, `run-reference`, `inject`, `score`, and `report`. Offline by default except `fetch --allow-network`. |

## Candidate Pipeline Interface

A candidate pipeline passed to `runner.py` or `cli.py report` is a standalone Python file defining:

```python
def analyze_light_curve(lc, config_dict=None) -> dict:
    ...
```

where `lc` is a `LightCurveData` object (`target_id`, `time`, `flux`, `flux_err`, `quality`, `flux_column`) and the returned dictionary includes at least:

- `target_id` (`str`)
- `period` (`float`, days)
- `epoch` (`float`)
- `depth` (`float`, fractional flux `(F_out - F_in) / F_out`)
- `detection_flag` (`bool`)

Optional diagnostic fields checked by Gate G unit tests include `n_dropped_nonfinite`, `period_grid_min`, `period_grid_max`, `period_grid_step`, `snr`, and `duration`.

## Open Protocol Parameters and Placeholders

The protocol drafts intentionally leave several numeric values open until pre-run registration. The package exposes each of them as an explicit configuration parameter rather than hard-coding unpublished findings:

| Parameter | Location | Default in Code | Status in Protocol Drafts |
| --- | --- | --- | --- |
| `targets` | `ProtocolConfig.targets` | `()` (empty) | Open until target pin & calibration/held-out split are frozen. |
| `tau_period` | `ToleranceConfig.tau_period` | `None` | Open; frozen from calibration residuals via `freeze_tolerances_from_calibration`. |
| `tau_depth` | `ToleranceConfig.tau_depth` | `None` | Open; frozen from calibration residuals when fractional depths exist. |
| `calibration_quantile` | `ToleranceConfig.calibration_quantile` | `None` | Open until registration freeze. |
| `alias_mode` | `ToleranceConfig.alias_mode` | `"strict"` | `"strict"` follows `PAPER-DRAFT.md` §2.6 (harmonic aliases are errors with secondary label); `"harmonic_set"` follows the `{1/2, 1, 2}` rule in the companion proposal. |
| `reference_control_fpr_ceiling` | `ToleranceConfig.reference_control_fpr_ceiling` | `None` | Open until registration freeze. |
| `exclusive_access_field` | `TargetSpec.exclusive_access_field` | `None` | Open until first live MAST metadata record is inspected (`data.py` checks common fields and excludes on ambiguity). |
| `min_period_days`, `max_period_days`, `n_periods`, `duration_grid_days` | `ReferenceConfig` | `0.5`, `20.0`, `2000`, `(0.04, 0.08, 0.12, 0.16, 0.24)` | Explicit placeholders for the registered reference BLS grid. |
| `flatten_window_length` | `ReferenceConfig` | `101` | Explicit placeholder (odd integer). |
| `detection_snr_threshold` | `ReferenceConfig` | `7.0` | Explicit placeholder for Kovács–Zucker–Mazeh SDE threshold. |
| `period_days`, `epoch_days`, `depth`, `in_transit_fraction_q`, `power_offset_days` | `SyntheticBoxConfig` | `3.5`, `1.0`, `0.01`, `0.03`, `0.7` | Explicit placeholders for the sealed noiseless box property test. |
| `timeout_seconds` | `ProtocolConfig.timeout_seconds` | `60.0` | Explicit placeholder for the registered wall-clock limit. |

## Running Offline

```bash
# Run the full offline test suite
python -m pytest -q

# Generate a synthetic box light curve and a candidate script
python -m silent_errors_tess inject --fault reference \
  --output-lc /tmp/box.npz --output-script /tmp/cand_ref.py

# Run the human-written reference pipeline on the synthetic light curve
python -m silent_errors_tess run-reference --input /tmp/box.npz
```
