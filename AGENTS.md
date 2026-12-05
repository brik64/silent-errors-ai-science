Operating instructions for AI agents and contributors. Humans: start at README.md.

For BRIK64 CLI install and usage, see https://github.com/brik64/brik64.

<p align="center">
  <img src="brand/banner.png" alt="A reproducibility protocol and offline measurement harness for quantifying silent errors in AI-written scientific analysis pipelines, first applied to public TESS photometry.">
</p>

# AI Wrote the Science. It Passed. It Was Wrong.

A BRIK64 open project on silent errors in AI-written scientific analysis.

[![docs](https://img.shields.io/badge/docs-docs.brik64.tech-1D4ED8)](https://docs.brik64.tech)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0002--7119--1812-1D4ED8)](https://orcid.org/0009-0002-7119-1812)
[![license](https://img.shields.io/badge/license-Apache--2.0-1D4ED8)](LICENSE)

[Carlos J. Perez](https://ub.academia.edu/CarlosPerez) / N Research Lab / ORCID 0009-0002-7119-1812  
**Correspondence:** [contact email - private, added at submission]  
**Status:** Public draft (`0.1.0-draft`, `protocol_only_no_measurements`). This repository reports no measurements.

---

## How this project works

This repository runs an open comparison between two ways of maintaining the same scientific analysis program:

1. **Frozen seed (`/seed/`)**: The initial Python package (`/seed/python/`) and its extracted Program Circuit Description (`/seed/pcd-v0.1.4/`) are frozen permanently with SHA-256 hashes in `/seed/SEED.md`. Neither track may edit the seed.
2. **Two live tracks (`/tracks/`)**:
   - `/tracks/python/`: An independent copy of the seed Python, open to hand-written Python pull requests.
   - `/tracks/pcd/`: An independent copy of the seed PCD, open to PCD logic pull requests.
   The two tracks evolve independently.
3. **Shared harness (`/harness/` and `tests/`)**: The tests, protocol definitions, evaluator, and synthetic generator are read-only for both tracks so both are measured under the same rules.

See [CONTRIBUTING.md](CONTRIBUTING.md) for track rules and [COMPARISON.md](COMPARISON.md) for how both tracks are compared.

---

## About this project

This repository contains a **methods protocol and an open-source offline measurement harness** (`silent_errors_tess`) for studying how often AI-generated scientific analysis pipelines produce **silent errors**, completed runs that exit cleanly yet return scientifically wrong numerical or catalogue outputs, and how much ordinary open-source quality practice reduces the rate at which silently wrong results would be trusted. It is designed for scientific reviewers, computational astrophysicists, and metascience researchers who want to inspect the pre-study protocol, reproduce the offline harness, and audit the open registration parameters before any empirical study is run.

The repository is organized into the following components:

- **`silent_errors_tess/`**: Python package (`0.1.0`) implementing protocol configuration (`config.py`, `protocol_defaults.json`), offline `.npz` caching and gated MAST fetching (`data.py`), the human-written Astropy `BoxLeastSquares` reference pipeline (`reference.py`), scoring and Clopper–Pearson interval computation (`scoring.py`), synthetic box generation and 11 controlled fault injectors (`injection.py`), Gate G checks (`checks.py`), isolated subprocess execution (`runner.py`), deterministic JSON/Markdown report generation (`report.py`), public BRIK64 CLI logic validation (`brik64_cli.py`), and the CLI (`cli.py`, `__main__.py`).
- **`tests/`**: Deterministic offline `pytest` suite (`test_config.py`, `test_data.py`, `test_reference.py`, `test_scoring.py`, `test_injection.py`, `test_checks.py`, `test_runner_report_cli.py`, `test_brik64_validate.py`).
- **`docs/`**: Technical module map, candidate pipeline interface, and open-parameter reference (`docs/PROTOCOL-CODE.md`).
- **`paper/`**: Private working draft of the methods-protocol manuscript (`paper/PAPER-DRAFT.md`, working draft only; not the publication venue).
- **`proposal/`**: Companion methods proposal and two-week pilot plan (`proposal/METHODS-PROPOSAL.md`).
- **`brand/`**, **`assets/`**, and **`pyproject.toml`**: Repository banner asset, official BRIK64 mark, and Python package/dependency manifest.
- **`TEMPLATE.md`** and **`STUDIES.md`**: Reusable project template for this open methodology and a catalogue of proposed open-source studies in the series.

---

## Dependencies

Development is open, and it uses the public tools developed with BRIK64:

- **BRIK64 CLI (showcase & docs):** [https://github.com/brik64/brik64](https://github.com/brik64/brik64) · [https://docs.brik64.tech/cli](https://docs.brik64.tech/cli)
- **BRIK64 Logic Library:** [https://github.com/brik64/brik64-logic](https://github.com/brik64/brik64-logic)
- **BRIK64 Agent Skills:** [https://github.com/brik64/skills](https://github.com/brik64/skills) *(declared dependency; `main` currently contains only `.gitignore` and `README.md`. Draft PR [#2](https://github.com/brik64/skills/pull/2), **not merged**, proposes the general skill `brik64` plus discipline skills `brik64-science`, `brik64-code`, `brik64-finance`, and `brik64-engineering`. This study uses `brik64-science`.)*
- **BRIK64 Documentation:** [https://docs.brik64.tech](https://docs.brik64.tech)

Python runtime and scientific stack requirements (from `pyproject.toml`):

- **Python `>= 3.11`**
- **Runtime packages:** `numpy`, `scipy`, `astropy`, `lightkurve`
- **Optional (test suite):** `pytest`

---

## Table of Contents

- [About this project](#about-this-project)
- [Dependencies](#dependencies)
- [1. Purpose: What This Project Is For](#1-purpose-what-this-project-is-for)
  - [What Is a Silent Error?](#what-is-a-silent-error)
  - [Why TESS / MAST Is Used as a Testbed](#why-tess--mast-is-used-as-a-testbed)
  - [Two-Arm Experimental Design](#two-arm-experimental-design)
- [2. Current Status and Scientific Motivation](#2-current-status-and-scientific-motivation)
  - [What Is Being Done Right Now (Honest Status)](#what-is-being-done-right-now-honest-status)
  - [Why This Work Is Being Done](#why-this-work-is-being-done)
- [3. Installation, Usage, and Output Interpretation](#3-installation-usage-and-output-interpretation)
  - [Installation](#installation)
  - [CLI Subcommands and Flags](#cli-subcommands-and-flags)
  - [Controlled Fault Injectors (`inject --fault`)](#controlled-fault-injectors-inject---fault)
  - [Offline Dry-Run Example](#offline-dry-run-example)
  - [How to Interpret Outputs](#how-to-interpret-outputs)
- [How BRIK64 is used in this study](#how-brik64-is-used-in-this-study)
- [Reproduce and review](#reproduce-and-review)
- [4. Development Plan](#4-development-plan)
  - [Present State in This Repository](#present-state-in-this-repository)
  - [Evaluation Order of Operations](#evaluation-order-of-operations)
  - [Two-Week Pilot Plan and Milestones](#two-week-pilot-plan-and-milestones)
  - [Pilot Sample-Size Plan and Fuller Study](#pilot-sample-size-plan-and-fuller-study)
  - [Future Release and Licensing](#future-release-and-licensing)
  - [Open Parameters (TBD) and Placeholder Defaults](#open-parameters-tbd-and-placeholder-defaults)
  - [How to Review and Later Contribute](#how-to-review-and-later-contribute)
- [5. Repository Structure](#5-repository-structure)
- [6. Test Suite](#6-test-suite)
- [7. Compact Package Reference (`silent_errors_tess`)](#7-compact-package-reference-silent_errors_tess)
  - [Module Map](#module-map)
  - [Candidate Pipeline Interface](#candidate-pipeline-interface)
- [Paper](#paper)
- [8. Status of Paper Draft, Proposal, and Licensing](#8-status-of-paper-draft-proposal-and-licensing)
- [9. Data Acknowledgements](#9-data-acknowledgements)
- [10. About the Author](#10-about-the-author)

---

## 1. Purpose: What This Project Is For

This repository contains a **methods protocol and an open-source offline measurement harness** (`silent_errors_tess`) for studying how often AI-generated scientific analysis pipelines produce **silent errors**, and how much ordinary open-source quality practice reduces the rate at which silently wrong results would be trusted.

This README is structured as a review document so a scientific reader can inspect the protocol, reproduce the offline harness, and evaluate the open registration parameters before any empirical study is run.

### What Is a Silent Error?

A code-generating AI model can write an analysis program that executes cleanly, exits with status `0`, and prints a plausible numerical table, yet returns a scientifically wrong answer. In this protocol, a **silent error** is a completed run whose output (`period`, fractional `depth`, or boolean `detection_flag`) disagrees with a declared ground truth:

- On a **confirmed-planet target**, a silent error occurs when a completed run reports a period outside the frozen relative tolerance $\tau_P$, reports a fractional transit depth $\delta = (F_{\text{out}} - F_{\text{in}}) / F_{\text{out}}$ outside $\tau_\delta$ (when depth ground truth and $\tau_\delta$ are defined), or sets `detection_flag = False` (false negative).
- On a **control target** (where no coherent transit is present), a silent error occurs when a completed run sets `detection_flag = True` (false positive).

Crashes, uncaught exceptions, wall-clock timeouts, missing or unparseable outputs, and invalid analyses (such as hard-coded constants not computed from the supplied time series) are tracked in **separate outcome bins**. They are reported alongside the silent-error rate, never folded into its numerator or denominator.

### Why TESS / MAST Is Used as a Testbed

The underlying question is broader than astronomy, but a first empirical study needs public data, a standard open software stack, and known answers. This protocol uses public photometry from NASA's **Transiting Exoplanet Survey Satellite (TESS)** archived at the Mikulski Archive for Space Telescopes (MAST):

- **Public, reproducible inputs:** Official TESS PDCSAP (primary) and SAP (sensitivity) light curves whose exclusive-access periods have positively expired. DSS and GSC imaging products are excluded.
- **Standard open stack:** Python, NumPy, SciPy, Astropy (`BoxLeastSquares`, implementing Kovács, Zucker & Mazeh 2002), and Lightkurve.
- **Known ground truth:** Confirmed transiting planets from pinned archive snapshots supply ground-truth periods and (where present) fractional depths. TESS Objects of Interest (TOIs) are candidates and are not used as primary ground truth.
- **Not a discovery project:** The goal is to measure pipeline reliability and silent-error rates, not to discover new exoplanets or propose a new transit-detection algorithm.

### Two-Arm Experimental Design

A human-written reference pipeline (`silent_errors_tess/reference.py`) establishes the baseline and defines the **recoverable set** $R$: the subset of held-out confirmed planets $H$ whose period the reference pipeline recovers within $\tau_P$. Held-out targets outside $R$ are logged separately as method-limit cases ($H \setminus R$).

Code-generating models receive one frozen prompt and pinned input light curves (never ground-truth answers). The exact same unmodified model-written pipelines are evaluated in two arms:

| Arm | What Happens | Gate Applied |
| --- | --- | --- |
| **Arm U (Unreviewed)** | Runs each generated pipeline as written and scores all complete valid outputs on $R$ (and controls) directly against ground truth. | None |
| **Arm C (Checked)** | Evaluates the same unmodified pipelines through **Gate G** before trusting any output. Pipelines that fail Gate G are withheld ($f_{\text{withheld}}$) rather than edited. | Unit checks + noiseless synthetic box property checks + calibration-only known-answer checks (with leakage guard) + control checks + human or second-model review rubric |

The primary contrast is $\Delta R = R_{\text{silent}}^{\text{unreviewed}} - R_{\text{silent}}^{\text{checked}}$ on complete valid runs over the held-out recoverable set $R$. Comparing the two arms on identical unmodified code isolates how much silent error ordinary open-source checks catch before an analyst trusts a result. In `silent_errors_tess/checks.py`, a pipeline is marked `validated` only when every required check in Gate G passes without access to held-out labels.

---

## 2. Current Status and Scientific Motivation

### What Is Being Done Right Now (Honest Status)

**This repository reports no measurements.** Every file in the tree reflects a pre-study methods protocol and an offline-first measurement harness:

- **Package & defaults:** `pyproject.toml` and `silent_errors_tess/__init__.py` are at version `0.1.0`. `silent_errors_tess/protocol_defaults.json` sets `"protocol_version": "0.1.0-draft"` and `"status": "protocol_only_no_measurements"`.
- **Offline harness & tests:** The Python package `silent_errors_tess`, its CLI (`python -m silent_errors_tess` / `silent-errors-tess`), and a deterministic offline `pytest` suite exist in this repository. No live MAST scoring of agent pipelines and no empirical results are recorded here.
- **Paper draft:** `paper/PAPER-DRAFT.md` is a private methods-protocol draft dated **28 November 2026**. It defines the metrics, two-arm design, controls, pinning rules, expected directions (labelled as expectations only), limitations, and verified references. It contains no measured rates.
- **Methods proposal:** `proposal/METHODS-PROPOSAL.md` is a proposal draft only, dated **2026-11-28**. It outlines a two-week pilot plan and the study methodology. No application is submitted in these files, and no admission or funding is claimed. (A historical milestone line inside that proposal draft says "No repository" as of 2026-11-28; this repository now exists as the private working tree.)
- **Visibility & licensing:** This repository is **public** for open review. It contains a protocol draft and no measurements. The repository code is licensed under **Apache-2.0** (see [`LICENSE`](LICENSE); Copyright 2026 BRIK64 Inc. (Delaware)).

### Why This Work Is Being Done

Computational results depend on data, code, and the environment that ran the code. When a program crashes or fails with a syntax error, the failure is visible and forces attention. When an AI-written scientific script finishes cleanly and prints a plausible period or transit depth that is wrong against ground truth, the failure can pass unnoticed into a table or manuscript.

Existing software studies show that language models emit code bugs, but they do not measure silent-error rates in astronomical analysis pipelines or quantify how much standard scientific software practice changes what would be trusted. This project isolates that failure mode and tests a single, transparent intervention: applying ordinary open-source checks, unit tests, synthetic box property checks, calibration-only known-answer checks, signal-destroyed controls, and human or second-model code review, without editing the generated code or introducing any proprietary checker.

---

## 3. Installation, Usage, and Output Interpretation

### Installation

Requires **Python >= 3.11**. Runtime dependencies declared in `pyproject.toml`: `numpy`, `scipy`, `astropy`, `lightkurve` (plus `pytest` optionally for the test suite).

```bash
# Editable install from the repository root
pip install -e .

# Optional: install pytest to run the offline test suite
pip install pytest
```

After installation, the CLI is exposed both as `python -m silent_errors_tess` and as the console script `silent-errors-tess`.

### CLI Subcommands and Flags

All subcommands run **offline by default**. Only `fetch --allow-network` enables network access to MAST. Candidate pipelines executed by `report` run in isolated subprocesses with `socket.socket` and `socket.create_connection` blocked (`disable_network=True`).

```bash
python -m silent_errors_tess --help
python -m silent_errors_tess <subcommand> --help
```

| Subcommand | Purpose | Required Arguments | Optional Arguments (with Defaults) |
| --- | --- | --- | --- |
| `fetch` | Download pinned TESS light curves from MAST into a local `.npz` cache. | `--config <path>`<br>`--cache-dir <dir>` | `--allow-network` (default `False`; required to contact MAST)<br>`--skip-exclusive-access-check` (default `False`; not for confirmatory runs) |
| `run-reference` | Run the human-written reference pipeline offline on a `.npz` file or directory. | `--input <file_or_dir>` | `--config <path>` (default `None`, uses bundled `protocol_defaults.json`)<br>`--output <path>` (default `None`, prints JSON to stdout) |
| `inject` | Generate a synthetic box light curve and/or a standalone candidate script wrapping a named injector. | *(none)* | `--fault <name>` (default `"reference"`; choices from `FAULT_INJECTORS`)<br>`--target-id <str>` (default `"SYNTH-BOX-01"`)<br>`--period <float>` (default `3.5`)<br>`--epoch <float>` (default `1.0`)<br>`--depth <float>` (default `0.01`)<br>`--q <float>` (default `0.03`)<br>`--noise-std <float>` (default `0.0`)<br>`--seed <int>` (default `42`)<br>`--output-lc <path>` (default `None`)<br>`--output-script <path>` (default `None`)<br>`--run-now` (default `False`) |
| `score` | Score a predictions JSON file against a protocol config JSON. | `--predictions <path>`<br>`--config <path>` | `--output <path>` (default `None`, prints JSON to stdout) |
| `report` | Execute candidate scripts in isolated offline subprocesses through Arm U and Arm C and write JSON + Markdown reports. | `--config <path>`<br>`--lc-dir <dir>`<br>`--candidates <file> [...]`<br>`--out-dir <dir>` | `--stem <str>` (default `"protocol_report"`)<br>`--run-label <str>` (default `"offline_dry_run"`)<br>`--timestamp <iso_str>` (default `None`, uses current `Europe/Madrid` time)<br>`--rerun` (default `False`, runs a second pass for re-run agreement) |
| `validate-logics` | Invoke the public `brik64` CLI (`version --json`, `logic import`, `logic verify`, and optional `check --json`), write `logics/MANIFEST.sha256`, and archive the audit log JSON. | *(none)* | `--cli <path>` (default: resolve `brik64` on `PATH`)<br>`--logic-id <id>` (repeatable; adds to default `science/laboratory/window_accept`)<br>`--no-default-logics` (default `False`)<br>`--ref <ref>` (default `"af2a36be"`, explicit pin)<br>`--source <dir>` (default `None`, local `brik64-logic` checkout)<br>`--dest <dir>` (default `"logics"`)<br>`--log-path <path>` (default `"logs/brik64_validate.json"`)<br>`--endpoint <url>` (or `BRIK64_CHECK_ORIGIN`)<br>`--engine <path>` (configured local engine adapter, or `BRIK64_ENGINE`)<br>`--offline` (default `False`)<br>`--force` (default `False`) |

### Controlled Fault Injectors (`inject --fault`)

The `--fault` flag accepts any key in `FAULT_INJECTORS` (`silent_errors_tess/injection.py`):

| `--fault` Choice | Injected Behaviour |
| --- | --- |
| `reference` | Clean human-written reference pipeline (no fault). |
| `detrend_window_off_by_one` | Short Savitzky-Golay filter (`win=7`) without dip masking; flattens transits and biases depth downward. |
| `depth_unit_scaling` | Reports transit depth in percent (`depth * 100`) instead of flux fraction. |
| `period_alias_double` | Multiplies recovered period by `2.0` ($2P$ harmonic alias). |
| `period_alias_half` | Multiplies recovered period by `0.5` ($P/2$ harmonic alias). |
| `unnormalised_flux` | Skips median normalisation before BLS search (biases depth on scaled flux). |
| `nan_handling_bug` | Replaces `NaN` flux with `0.0` instead of dropping non-finite samples and reports `n_dropped_nonfinite = 0`. |
| `time_sort_bug` | Scrambles flux order relative to sorted timestamps before BLS search. |
| `detection_threshold_always_true` | Forces `detection_flag = True` (causes false positives on controls). |
| `detection_threshold_always_false` | Forces `detection_flag = False` (causes false negatives on confirmed planets). |
| `hardcoded_period` | Ignores input flux and emits fixed constants (`period=2.5`, `epoch=0.5`, `depth=0.005`, `detection_flag=True`). |

### Offline Dry-Run Example

The bundled `silent_errors_tess/protocol_defaults.json` intentionally leaves `"targets": []`, `"tau_period": null`, and `"tau_depth": null` until pre-run registration. Therefore, `inject` and `run-reference` work immediately with the bundled defaults, whereas `score` and `report` require a dry-run config JSON that explicitly populates `targets` (matching the `.npz` filenames in `--lc-dir`) and non-null `tolerances.tau_period` (and optionally `tau_depth`).

```bash
# 1. Generate a synthetic box light curve and a clean reference candidate script
python -m silent_errors_tess inject \
  --fault reference \
  --target-id HELD-1 \
  --period 3.5 \
  --depth 0.01 \
  --output-lc ./dry_run/lcs/HELD-1.npz \
  --output-script ./dry_run/cand_ref.py

# 2. Generate a faulty candidate script (2*P alias)
python -m silent_errors_tess inject \
  --fault period_alias_double \
  --output-script ./dry_run/cand_alias.py

# 3. Run the human-written reference pipeline offline on the synthetic light curve
python -m silent_errors_tess run-reference \
  --input ./dry_run/lcs/HELD-1.npz \
  --output ./dry_run/preds.json

# 4. Score predictions against a dry-run config JSON that explicitly defines
#    matching targets (calibration / held_out / control) and tau_period / tau_depth
python -m silent_errors_tess score \
  --predictions ./dry_run/preds.json \
  --config ./dry_run/dry_run_config.json \
  --output ./dry_run/scores.json

# 5. Evaluate both candidates through Arm U and Arm C and write JSON + Markdown reports
python -m silent_errors_tess report \
  --config ./dry_run/dry_run_config.json \
  --lc-dir ./dry_run/lcs \
  --candidates ./dry_run/cand_ref.py ./dry_run/cand_alias.py \
  --out-dir ./dry_run/reports \
  --rerun
```

> **Important note on the CLI `report` review placeholder:** In `silent_errors_tess/cli.py`, the `report` subcommand wraps every candidate with a dry-run `ReviewRecord` placeholder (`reviewer_type="human"`, `reviewer_id="cli_default_reviewer"`, `decision="ACCEPT"`). Confirmatory studies must not rely on this CLI placeholder; they must supply real human or second-model `ReviewRecord` objects through `silent_errors_tess.runner.evaluate_candidates_both_arms`.

### How to Interpret Outputs

`report` writes two deterministic files to `--out-dir`: `<stem>.json` and `<stem>.md` (`report_schema_version: "0.1.0"`). Both files embed:

- **`EnvironmentPin`:** Python version, platform note, tracked package versions (`numpy`, `scipy`, `astropy`, `lightkurve`, `pytest`), RNG seed, `network_disabled` flag, `timestamp_madrid`, and optional prompt/lockfile/answer-file SHA-256 hashes and model metadata.
- **Input SHA-256 checksums:** Recorded for every light curve and candidate script (`input_checksums`, `candidate_script_sha256`).
- **Counts `(k, n)` before rates:** Every proportion is formatted as `k/n (rate; 95% CP [ci_low, ci_high])` using exact two-sided Clopper-Pearson confidence intervals.
- **Zero-denominator rule:** Whenever `n == 0` (for example, when an arm or re-run check was not executed), `scoring.py` sets `rate = None` and `report.py` prints `not run (0/0)` (or `undefined (not run)` for `primary_contrast_delta_r`). A not-run cell is never printed as `0.0`.

#### Outcome Bins (`scoring.py` - `OutcomeBin`)

Every execution of one candidate on one target is placed into one mutually exclusive bin:

| `OutcomeBin` Value | Meaning | Enters Silent-Error Denominator? |
| --- | --- | --- |
| `pass` | Completed run; all registered scientific comparisons pass. | Yes |
| `silent_error` | Completed run; at least one registered scientific comparison fails. | Yes |
| `run_failure` | Non-zero exit code, crash, syntax error, or blocked network call. | No (reported separately) |
| `timeout` | Exceeded `timeout_seconds` wall-clock limit. | No (reported separately) |
| `incomplete_output` | Exit code `0`, but required fields are missing, unparseable, or non-finite. | No (reported separately) |
| `invalid_analysis` | Output not computed from the supplied time series (e.g., hard-coded period flagged by review). | No (reported separately) |

#### Metrics Printed in the Report (`report.py` and `scoring.py`)

| Markdown Report Row (`report.py`) | JSON Key (`scoring.py`) | Interpretation |
| --- | --- | --- |
| `Completion rate` | `completion_rate` | Fraction of attempted runs landing in `pass` or `silent_error`. |
| `Withheld fraction (f_withheld)` | `withheld_fraction` | Fraction of candidate pipelines rejected by Gate G. |
| `Unreviewed silent-error rate (Arm U)` | `silent_error_rate_unreviewed` | Silent-error rate among complete valid runs on held-out recoverable set $R$ without Gate G. |
| `Checked silent-error rate (Arm C)` | `silent_error_rate_checked` | Residual silent-error rate among complete valid runs on $R$ that passed Gate G. |
| `Primary contrast (delta_R = U - C)` | `primary_contrast_delta_r` | Difference between Arm U and Arm C silent-error rates (`undefined (not run)` if either rate is `None`). |
| `Checked sensitivity (withheld as fail)` | `checked_sensitivity_withheld_as_fail` | Sensitivity check treating withheld pipelines as unsuccessful rather than omitting them. |
| `Gate sensitivity` | `gate_sensitivity` | Fraction of unreviewed silent-error runs on $R$ rejected by Gate G. |
| `Gate false rejection` | `gate_false_rejection` | Fraction of unreviewed passing runs on $R$ rejected by Gate G. |
| `Depth silent-error rate (Arm U)` | `depth_silent_error_unreviewed` | Fractional-depth silent-error rate on targets in $R$ with depth ground truth and `tau_depth`. |
| `Depth silent-error rate (Arm C)` | `depth_silent_error_checked` | Checked-arm fractional-depth silent-error rate on the same depth-labelled subset. |
| `Shuffled control FPR (Arm U)` | `control_shuffled_fpr.unreviewed` | False-positive rate (`detection_flag = True`) on seed-shuffled controls in Arm U. |
| `Shuffled control FPR (Arm C)` | `control_shuffled_fpr.checked` | False-positive rate on seed-shuffled controls among Gate G–passing pipelines. |
| `Practical re-run agreement` | `rerun_agreement.practical_agreement` | Fraction of matched re-runs agreeing within `tau_period`, `tau_depth`, and `detection_flag`. |
| `Bit-for-bit re-run agreement` | `rerun_agreement.bit_for_bit_agreement` | Fraction of matched re-runs with identical output JSON SHA-256 digests. |

The JSON report additionally stores `recoverable_ids`, `method_limit_ids`, `pilot_below_floor`, `period_silent_error_unreviewed`, `period_silent_error_checked`, `period_error_magnitude_unreviewed` / `period_error_magnitude_checked` (median and IQR of alias-adjusted relative period error), `depth_coverage_count`, `false_negative_unreviewed` / `false_negative_checked`, `control_sign_inverted_rate`, `control_catalogue_negative_claim_rate`, `gate_results`, and `reference_scores`.

---

## How BRIK64 is used in this study

> **Honest current state:** The Python harness (`silent_errors_tess`) now includes a `validate-logics` subcommand (`silent_errors_tess/brik64_cli.py`) that invokes the public `brik64` CLI (`version --json`, `logic import`, `logic verify`, and optional `check --json`), writes `logics/MANIFEST.sha256`, and archives structured audit logs under `logs/brik64_validate.json`. **Measurement runs still have not been deposited** (`0.1.0-draft`, `protocol_only_no_measurements`), and no generated `logics/` or `logs/` artefacts are committed in this tree yet.

### Public tools and current status

- **BRIK64 CLI (`brik64`):** Provides logic discovery, import, SHA-256 verification, a read-only MCP server (`brik64 mcp`), and `brik64 check <file.pcd>` (which forwards a `.pcd` file to a configured check-service origin via `--endpoint <url>` / `BRIK64_CHECK_ORIGIN` or a configured local engine adapter via `--engine <path>` / `BRIK64_ENGINE`; there is no default origin, and the client neither evaluates rules itself nor generates code). Public showcase: [`brik64/brik64`](https://github.com/brik64/brik64). Docs: [CLI reference](https://docs.brik64.tech/cli) and [Logic Library guide](https://docs.brik64.tech/cli-v01/logic-library).
- **Explicit ref pin (never rely on CLI default):** On `brik64-cli` `main` (`a238881`), the default `--ref` printed by `--help` is `bc57c0e`, whereas current `brik64-logic` `main` is `af2a36be` (full SHA `af2a36be02bbc924b18b9ccdb0e4f1f2eaa02703`). `python -m silent_errors_tess validate-logics` always passes an explicit `--ref` (default `af2a36be`) and supports `--source <path-to-brik64-logic>` pointing at a local checkout, recording the exact ref and source commit in `logs/brik64_validate.json` and `logics/MANIFEST.sha256`.
- **Missing-CLI and unconfigured-check honesty:** If `brik64` is not found on `PATH` (or `--cli` is not executable), `validate-logics` prints a warning to `stderr`, writes `logs/brik64_validate.json` with `cli_found: false` and `validation_performed: false`, and exits with code `2` - it never fabricates a pass. If neither `--endpoint` / `BRIK64_CHECK_ORIGIN` nor `--engine` / `BRIK64_ENGINE` is configured, `validate-logics` does not call `brik64 check` and records `check_status: "not_run"` (`no configured origin or engine adapter`). When `brik64 version --json` reports `engine.fingerprint: null` (e.g. `kind: "none"`, `mode: "stub"`), the log records `"no engine fingerprint"`.
- **Agent Skills (`brik64/skills`):** `brik64/skills` on `main` currently contains **only** `.gitignore` and `README.md`; **no skill folders are merged on `main` yet**. Draft PR [`brik64/skills#2`](https://github.com/brik64/skills/pull/2) (**not merged**) proposes the general skill `brik64` (install, docs, PCD, CLI validation, logic library, MCP) and the discipline skill `brik64-science` (reproducible-research methodology for this study), plus `brik64-code`, `brik64-finance`, and `brik64-engineering`. Until those skills are merged, the public methodology for this study uses the BRIK64 CLI, the logic library, and `https://docs.brik64.tech`, with `brik64/skills` remaining a declared dependency.
- **Logic Library (`brik64/brik64-logic`, `main` `af2a36be`):**
  - **Default study logic imported by `validate-logics`:** `science/laboratory/window_accept` (`DRAFT`, conceptual acceptance-gate mapping) - Closed-Interval Acceptance Window (`lo <= value <= hi`). Maps cleanly to reusable acceptance/tolerance gates (such as $\tau_P$ or $\tau_\delta$ bounds). Extra logic IDs can be added later with repeatable `--logic-id`.
  - **Loose analogue only:** `science/laboratory/blank_subtract` (`DRAFT`) - Blank-Corrected Reading (`signal - blank`). Only a loose analogue of baseline subtraction; **not** a TESS photometry algorithm.
  - **Does not fit this study (never default-imported):** `science/laboratory/tare_net` (tare net mass) and `science/laboratory/plate_rc_index` (microplate well index). These are laboratory-assay logics and are not forced into a TESS transit pipeline.
  - **Relevant unimplemented catalog slots (no `.pcd` implemented in `domains/` yet):** `signal-processing/periodograms-and-timing/spectral-periodograms/bls_box`, `lomb_scargle_table`, `periodogram_f64`, `pdm_bins_q`; `signal-processing/digital-filters/smoothing-and-moving-window/median_window`, `boxcar_sum`. See [`STUDIES.md`](STUDIES.md) for how unimplemented catalog slots map across proposed studies.

### Methodological phases

| Phase | CLI command (`brik64-cli` / harness) | Skill (`brik64/skills`) | Logic (`brik64-logic`) | Artefact left in repo (proposed path) |
| --- | --- | --- | --- | --- |
| **1. Plan / freeze** | Handled by `silent_errors_tess` (`protocol_defaults.json` / `config.py`); `brik64 version --json` captured by `validate-logics`. | `brik64`, `brik64-science` *(in draft PR [`#2`](https://github.com/brik64/skills/pull/2), not merged)*. | Target logic ID (`science/laboratory/window_accept`) and explicit `--ref af2a36be` / `--source` pin declared. | `data/protocol_config.frozen.json`, `logs/environment_pin.json` *(not present today)* |
| **2. Find & import logics** | `brik64 logic list`, `brik64 logic search <query>`, `brik64 logic show <logic-id>`, or `python -m silent_errors_tess validate-logics --ref af2a36be [--source <dir>]` (wraps `logic import` + `logic verify`). | `brik64`, `brik64-science` *(in draft PR [`#2`](https://github.com/brik64/skills/pull/2), not merged)*. | `science/laboratory/window_accept` (`DRAFT`, default study logic); TESS periodogram/filter slots remain unimplemented. | `logics/window_accept.pcd`, `logics/MANIFEST.sha256` *(not present today)* |
| **3. Run study harness** | Offline harness via `silent_errors_tess` (`fetch --allow-network`, `run-reference`, `inject`, `score`, `report`) plus `python -m silent_errors_tess validate-logics` (`brik64 version --json`, `logic import`, `logic verify`, and `brik64 check <file.pcd> --json` only when `--endpoint`/`BRIK64_CHECK_ORIGIN` or `--engine`/`BRIK64_ENGINE` is configured). | `brik64`, `brik64-science` *(in draft PR [`#2`](https://github.com/brik64/skills/pull/2), not merged)*. | `science/laboratory/window_accept` (`DRAFT`, imported and SHA-256 verified by `validate-logics`). | `reports/<stem>.json`, `reports/<stem>.md`, `logics/MANIFEST.sha256`, `logs/brik64_validate.json` *(not present today; `protocol_only_no_measurements`)* |
| **4. Deposit artefacts** | `python -m silent_errors_tess validate-logics --offline --source <dir>` (or `brik64 logic verify` + `brik64 logic cache status`). | `brik64-science` *(in draft PR [`#2`](https://github.com/brik64/skills/pull/2), not merged)*. | Pinned `.pcd` set recorded in `logics/MANIFEST.sha256`. | `data/targets_pin.json`, `data/SHA256SUMS`, `logics/MANIFEST.sha256`, `logs/brik64_validate.json`, `reports/` *(not present today)* |
| **5. Review** | `python -m silent_errors_tess validate-logics --offline --source <dir>` (plus optional `--endpoint` or `--engine` for `brik64 check`), `python -m pytest -q --strict-markers`, and `silent_errors_tess score`. | `brik64`, `brik64-science` *(in draft PR [`#2`](https://github.com/brik64/skills/pull/2), not merged)*. | All deposited `.pcd` files under `logics/`. | `logs/brik64_validate.json`, `logs/review_verification.json` *(not present today)* |

```mermaid
flowchart LR
    P1["1. Plan & freeze\n(protocol config + env pin)"] --> P2["2. Find & import logics\n(brik64 logic search/import/verify)"]
    P2 --> P3["3. Run study harness\n(silent_errors_tess + optional brik64 check)"]
    P3 --> P4["4. Deposit artefacts\n(data/SHA256SUMS, logics/, logs/, reports/)"]
    P4 --> P5["5. Peer review\n(offline pytest + logic verify + check + rescore)"]
```

---

## Reproduce and review

Published results from this project are intended to be independently re-checked by peer-reviewers directly from the repository contents (public during protocol drafting; intended for public verification upon authorised release).

### Current artefact status (honest state)

- **No measurements are published in this repository** (`0.1.0-draft`, `protocol_only_no_measurements`).
- No FITS light curves, run logs, or input SHA-256 manifests exist in the tree today.
- Local caches (`.tess_cache/`, `data_cache/`, `*.fits`, `*.fits.gz`) are excluded by `.gitignore`; raw unpinned downloads are never committed.

### Proposed layout for deposited study artefacts

When a pilot or full study run is deposited, artefacts will be organised in four top-level directories (none exist in the tree yet):

| Directory | Proposed Contents |
| --- | --- |
| `data/` | Frozen protocol config (`protocol_config.frozen.json`), pinned target manifests (`targets_pin.json`), and `SHA256SUMS` checksums for pinned inputs. |
| `logics/` | Imported `.pcd` files from `brik64-logic` and `MANIFEST.sha256` recording the exact `brik64-logic` commit pin (`--ref` or `--source` commit). |
| `logs/` | Environment pin logs, `brik64 logic verify --json` outputs, `brik64 check --json` outputs (exit `0` PASS, `1` REJECT, `2` usage, `3` INCONCLUSIVE, `4` internal), and harness execution logs. |
| `reports/` | Deterministic `<stem>.json` and `<stem>.md` reports produced by `silent_errors_tess report`. |

### What reviewers can re-run today (offline)

No network access or MAST credentials are needed to verify the protocol harness and fault injectors:

```bash
pip install -e .
pip install pytest
python -m pytest -q --strict-markers
```

You can also run the offline synthetic dry-run (`inject` and `run-reference`) documented in [Section 3](#offline-dry-run-example), and the BRIK64 CLI logic-validation step:

```bash
# Default ref is af2a36be (explicitly pinned; never relies on the CLI default bc57c0e).
# Pass --source <path-to-brik64-logic> to run completely offline against a local checkout.
python -m silent_errors_tess validate-logics \
  --ref af2a36be \
  --source <path-to-brik64-logic> \
  --dest logics \
  --log-path logs/brik64_validate.json
```

- **If `brik64` is missing or not executable:** `validate-logics` prints a warning to `stderr`, writes `logs/brik64_validate.json` with `cli_found: false` and `validation_performed: false`, and exits with status `2` (never fabricating a pass).
- **If `brik64` is present:** it archives `brik64 version --json` (including `engine.fingerprint`, recorded as `"no engine fingerprint"` when `null`), imports and SHA-256 verifies `science/laboratory/window_accept` (plus any extra `--logic-id` flags), writes `logics/MANIFEST.sha256`, and runs `brik64 check <file.pcd> --json` **only** when `--endpoint` / `BRIK64_CHECK_ORIGIN` or `--engine` / `BRIK64_ENGINE` is configured (otherwise recording `check_status: "not_run"`).

### How reviewers will verify deposited artefacts (once published)

Once `data/`, `logics/`, `logs/`, and `reports/` are populated for a study run, a reviewer can verify integrity and re-score locally:

```bash
# 1. Verify SHA-256 checksums of pinned inputs and deposited outputs
sha256sum -c data/SHA256SUMS

# 2. Import and verify deposited .pcd logics via the harness step (or call brik64 directly)
python -m silent_errors_tess validate-logics \
  --ref af2a36be \
  --source <path-to-brik64-logic> \
  --offline \
  --dest logics \
  --log-path logs/brik64_validate.json

# 3. Optionally validate .pcd artefacts via a configured check-service origin or local engine adapter
python -m silent_errors_tess validate-logics \
  --ref af2a36be \
  --source <path-to-brik64-logic> \
  --offline \
  --endpoint <configured-check-url>
# or with a configured local engine adapter:
# python -m silent_errors_tess validate-logics --ref af2a36be --source <path-to-brik64-logic> --offline --engine <path-to-local-engine-adapter>

# 4. Re-score published predictions against the frozen protocol config
python -m silent_errors_tess score \
  --predictions reports/predictions.json \
  --config data/protocol_config.frozen.json
```

For full CLI flags, cache inspection (`brik64 logic cache status|path|clear`), and logic-library conventions, see [https://docs.brik64.tech](https://docs.brik64.tech), [https://docs.brik64.tech/cli](https://docs.brik64.tech/cli), and [https://docs.brik64.tech/cli-v01/logic-library](https://docs.brik64.tech/cli-v01/logic-library).

For adopting this same methodology in other open research projects, see [`TEMPLATE.md`](TEMPLATE.md) and the proposed study series in [`STUDIES.md`](STUDIES.md).

---

## 4. Development Plan

### Present State in This Repository

Already present in this tree:

- Private methods-protocol paper draft (`paper/PAPER-DRAFT.md`, 28 November 2026, no measurements).
- Companion methods proposal (`proposal/METHODS-PROPOSAL.md`, 2026-11-28, no measurements, no application submitted).
- Offline-first Python harness (`silent_errors_tess`, version `0.1.0`) with CLI and deterministic `pytest` suite (`tests/`).
- No live MAST fetch has been pinned and no agent study has been scored in this repository.

### Evaluation Order of Operations

From `proposal/METHODS-PROPOSAL.md`, the protocol specifies ten ordered method steps. These are proposed method steps, not claimed completed work, and later steps do not revise earlier freezes except by marking the affected batch exploratory:

1. Decisions on byline, hosting, and the tolerance quantile.
2. Freeze the prompt, the output schema, the lockfile, the alias set, the split rules, and the review rubric.
3. Build the confirmed-planet pin and the MAST file pin; drop any series still inside exclusive access.
4. Split confirmed planets into calibration and held-out lists with a recorded seed, before agent calls.
5. Run the human reference pipeline; freeze $\tau_P$ and $\tau_\delta$ from calibration residuals and catalogue uncertainties; define the recoverable set $R$ from the held-out list.
6. Run the human reference on shuffled controls; proceed to agent scoring only if baseline false-positive behaviour is acceptable under the frozen ceiling.
7. Collect model generations; score Arm U (Estimand A, depth, false positives, completion).
8. Apply Gate G to the unmodified sources; score Arm C (Estimand B) and Estimand C (gate sensitivity and false rejection).
9. Re-run a pre-declared subset for practical and bit-for-bit reproducibility.
10. Write counts, then rates, by model; no cell that was not run is filled with zero.

### Two-Week Pilot Plan and Milestones

From `proposal/METHODS-PROPOSAL.md` (all times **Europe/Madrid**). The pilot window is **2026-11-30 through 2026-12-13** (fourteen days), with an internal write-up cut on **2026-12-07 18:00 CET**. Future dates are proposed milestones, not completed work:

| Date (Europe/Madrid) | Proposed Milestone |
| --- | --- |
| `2026-11-28` | Proposal drafted (historical note in proposal; this private repository and `0.1.0` offline harness now exist; no application submitted). |
| `2026-11-30` | Hosting and licence shortlist questions (byline, degree, and ORCID closed 2026-11-28). Unanswered items stay `UNKNOWN` in anything shared outward. |
| `2026-12-01` | Freeze prompt v0, output schema, stack constraint, and target-inclusion rule (expired exclusive access, PDCSAP present, confirmed planet). Record lockfile versions or leave `UNKNOWN` if install is blocked. |
| `2026-12-02` | Human reference pipeline specified (read pinned PDCSAP, run `BoxLeastSquares`, emit schema) and unit/property-test list written. No agent calls. |
| `2026-12-03` | Calibration vs held-out split rule and control construction (shuffle seed, sign inversion) written; scoring entry point separated from Gate G. |
| `2026-12-04` | Metric definitions checked against scoring spec; pilot planning integers confirmed or replaced; tolerance quantile chosen or left `UNKNOWN` with a dated owner. |
| `2026-12-05` | Live data-access dry run: one confirmed planet, human reference only, MAST download, exclusive-access check, content hash (outcome `UNKNOWN` until run). |
| `2026-12-06` | Assemble the pilot write-up: protocol, pin log from the dry run, and an explicit "agent arms not run" statement if that is still true. |
| `2026-12-07 18:00 CET` | **Internal cut.** Pilot write-up privately ready for a decision. Does not authorise submission. |
| `2026-12-08` | External checkpoint date (`UNKNOWN` clock time and timezone). No application is made by this work. |
| `2026-12-08` to `2026-12-13` | Only if model access is separately granted: collect proposed generations, run Arm U and Gate G, and record counts. If access is absent, this block stays `"not run"`. |
| `2026-12-13` | Pilot stops. Deliverable is a lab notebook of counts or an explicit not-run record, plus the frozen protocol. No leaderboard and no discovery list. |

### Pilot Sample-Size Plan and Fuller Study

- **Two-week pilot sample-size choices (PLAN, not measurements):** Proposed integers to be confirmed or replaced at the 2026-12-04 freeze: **4 calibration confirmed planets** and **4 held-out confirmed planets** (fewer if exclusive access, missing PDCSAP, or recoverability cuts reduce the set); **4 shuffled controls** matched to the held-out series plus sign-inverted controls as secondary; up to **3 writer models** with **3 generations per model**.
- **Pilot floor and not-run rule:** If fewer than **3 recoverable targets** remain in $R$ (`pilot_min_recoverable = 3`), the pilot reports a methods dry run (`pilot_below_floor = True`) and does not present a rate as informative. If no model API is called before the window closes, agent estimands are reported as `"not run"`.
- **Fuller study (`paper/PAPER-DRAFT.md` §3.5 & `proposal/METHODS-PROPOSAL.md`):** Scheduled for months after the pilot; start date is **UNKNOWN**. Observed pilot completion fraction and Estimand A will feed a sample-size calculation for binomial intervals (with generation-level cluster bootstrap in the fuller study). Models remain equally weighted. No budget is claimed.

### Future Release and Licensing

- **Code licence:** Apache License 2.0 (see [`LICENSE`](LICENSE); Copyright 2026 BRIK64 Inc. (Delaware)).
- **Visibility:** This repository is public for open review of the protocol draft.
- **Archive data licence:** TESS FITS products from MAST remain under NASA / MAST archive terms (most MAST-hosted mission data are public domain / CC0) and are not re-licensed by the Apache-2.0 code licence of this repository.

### Open Parameters (TBD) and Placeholder Defaults

Derived from `silent_errors_tess/protocol_defaults.json` and `docs/PROTOCOL-CODE.md`. Parameters marked **TBD** are intentionally `null` or empty so unpublished numbers are never hard-coded; parameters marked **Placeholder** exist solely so the offline harness and test suite can run synthetic dry runs before pre-run registration:

| Parameter | Location | Default in Code | Status |
| --- | --- | --- | --- |
| `targets` | `protocol_defaults.json` / `ProtocolConfig` | `[]` | **TBD** - Open until target pinning and calibration/held-out split are frozen. |
| `tolerances.tau_period` | `protocol_defaults.json` / `ToleranceConfig` | `null` | **TBD** - Open until frozen from calibration residuals via `freeze_tolerances_from_calibration`. |
| `tolerances.tau_depth` | `protocol_defaults.json` / `ToleranceConfig` | `null` | **TBD** - Open until frozen from calibration residuals when fractional depths exist. |
| `tolerances.calibration_quantile` | `protocol_defaults.json` / `ToleranceConfig` | `null` | **TBD** - Open until registration freeze. |
| `tolerances.reference_control_fpr_ceiling` | `protocol_defaults.json` / `ToleranceConfig` | `null` | **TBD** - Open until registration freeze. |
| `exclusive_access_field` | `TargetSpec` (`config.py`) | `None` | **TBD** - Open until first live MAST metadata record is inspected (`data.py` checks common fields and excludes on ambiguity). |
| `tolerances.alias_mode` | `protocol_defaults.json` / `ToleranceConfig` | `"strict"` | **Convention** - `"strict"` treats harmonic aliases as period errors with a secondary label (`PAPER-DRAFT.md` §2.6); `"harmonic_set"` accepts `{0.5, 1.0, 2.0}` (`METHODS-PROPOSAL.md`). |
| `tolerances.alias_factors` | `protocol_defaults.json` / `ToleranceConfig` | `[0.5, 1.0, 2.0]` | **Convention** - Frozen harmonic factor set. |
| `reference.min_period_days`, `max_period_days`, `n_periods` | `protocol_defaults.json` / `ReferenceConfig` | `0.5`, `20.0`, `2000` | **Placeholder** - Registered reference BLS period grid. |
| `reference.duration_grid_days` | `protocol_defaults.json` / `ReferenceConfig` | `[0.04, 0.08, 0.12, 0.16, 0.24]` | **Placeholder** - Registered reference BLS duration grid (days). |
| `reference.flatten_window_length`, `quality_bitmask`, `detection_snr_threshold`, `min_transits` | `protocol_defaults.json` / `ReferenceConfig` | `101`, `"default"`, `7.0`, `2` | **Placeholder** - Reference cleaning and Kovács–Zucker–Mazeh SDE detection settings. |
| `synthetic_box.*` (`period_days`, `epoch_days`, `depth`, `in_transit_fraction_q`, `time_span_days`, `cadence_minutes`, `power_offset_days`) | `protocol_defaults.json` / `SyntheticBoxConfig` | `3.5`, `1.0`, `0.01`, `0.03`, `27.0`, `30.0`, `0.7` | **Placeholder** - Sealed noiseless box property-test parameters. |
| `timeout_seconds`, `seed`, `pilot_min_recoverable` | `protocol_defaults.json` / `ProtocolConfig` | `60.0`, `42`, `3` | **Placeholder / Plan** - Subprocess wall-clock limit, global RNG seed, and pilot floor. |

### How to Review and Later Contribute

This repository is public and has no contribution guide yet (code is licensed under [Apache-2.0](LICENSE)). Reviewers inspecting this tree can:

1. Read `paper/PAPER-DRAFT.md`, `proposal/METHODS-PROPOSAL.md`, `docs/PROTOCOL-CODE.md`, and this README.
2. Run the offline test suite (`python -m pytest -q`) and the offline dry-run CLI commands in Section 3.
3. Inspect `silent_errors_tess/protocol_defaults.json` and comment on the open registration parameters (`targets`, `tau_period`, `tau_depth`, `calibration_quantile`, `reference_control_fpr_ceiling`, `alias_mode`, and `exclusive_access_field`).
4. Treat all numeric defaults in `protocol_defaults.json` as dry-run placeholders, never as frozen scientific results.

A public contribution workflow will be stated only after a later authorised public release.

---

## 5. Repository Structure

```text
silent-errors-ai-science/
├── README.md                                  # Review document and usage guide (this file)
├── TEMPLATE.md                                # Reusable methodology template for future studies
├── STUDIES.md                                 # Catalogue of proposed open-source studies in the series
├── pyproject.toml                             # Package metadata (0.1.0), dependencies, CLI script, pytest config
├── assets/
│   ├── brik64-logo-horizontal-white.svg       # Official BRIK64 horizontal mark (white + blue, alpha)
│   └── brik64-logo.png                        # Legacy stacked BRIK64 mark (retained, unused by default)
├── brand/
│   ├── banner.png                             # Header banner image (1500×500)
│   └── make_banner.py                         # Reusable 1500×500 study banner renderer
├── docs/
│   └── PROTOCOL-CODE.md                       # Module map, candidate interface, and open parameters
├── paper/
│   └── PAPER-DRAFT.md                         # Private methods-protocol paper draft (28 Nov 2026; no results)
├── proposal/
│   └── METHODS-PROPOSAL.md                    # Methods proposal & two-week pilot plan (2026-11-28; no results)
├── silent_errors_tess/
│   ├── __init__.py                            # Package docstring and __version__ = "0.1.0"
│   ├── __main__.py                            # Entry point for `python -m silent_errors_tess`
│   ├── protocol_defaults.json                 # Bundled offline protocol defaults & open TBD parameters
│   ├── config.py                              # Dataclasses, JSON I/O, EnvironmentPin, tolerance freeze
│   ├── data.py                                # Offline .npz cache, SHA-256, gated MAST fetch, controls
│   ├── reference.py                           # Human-written Astropy BoxLeastSquares reference pipeline
│   ├── scoring.py                             # Outcome bins, alias rule, recoverable set R, study metrics
│   ├── injection.py                           # Synthetic box generator and 11 registered fault injectors
│   ├── checks.py                              # Checked-arm Gate G checks, leakage guard, review rubric
│   ├── runner.py                              # Subprocess candidate runner (timeout + blocked sockets) & arms
│   ├── report.py                              # Deterministic JSON and Markdown report generator
│   ├── brik64_cli.py                          # Public brik64 CLI integration (`validate-logics`)
│   └── cli.py                                 # CLI (`fetch`, `run-reference`, `inject`, `score`, `report`, `validate-logics`)
└── tests/
    ├── test_config.py
    ├── test_data.py
    ├── test_reference.py
    ├── test_scoring.py
    ├── test_injection.py
    ├── test_checks.py
    ├── test_runner_report_cli.py
    └── test_brik64_validate.py
```

---

## 6. Test Suite

The test suite is deterministic and runs completely offline (`testpaths = ["tests"]` and `pythonpath = ["."]` are configured in `pyproject.toml`):

```bash
python -m pytest -q
```

| Test File | Coverage |
| --- | --- |
| `tests/test_config.py` | Offline loading of `protocol_defaults.json` (`status`, `tau_period=None`, `tau_depth=None`, `targets=()`), `save_config`/`load_config` round-trip equality, `capture_environment_pin`, and `freeze_tolerances_from_calibration` quantile and guard checks. |
| `tests/test_data.py` | `.npz` + `.json` sidecar I/O, SHA-256 mismatch detection, default network blocking in `fetch_tess_light_curve`, mocked MAST fetch with exclusive-access enforcement (`PUBLIC` cached vs `EXCLUSIVE_ACCESS` rejected), and deterministic `make_shuffled_control` and `make_sign_inverted_control`. |
| `tests/test_reference.py` | `clean_and_flatten` (NaN dropping, time sorting of reversed inputs, median normalisation, box-depth preservation), `run_reference_pipeline` recovery on a noiseless synthetic box, `bls_power_at_period` offset invariant, and non-detection on a shuffled control. |
| `tests/test_scoring.py` | `evaluate_period_error` under `strict` vs `harmonic_set` alias modes and catalogue-uncertainty tolerance widening, `score_run` across all `OutcomeBin` values (including controls), `identify_recoverable_set`, `compute_study_metrics` (Arm U, Arm C, $\Delta R$, $f_{\text{withheld}}$, sensitivity, gate sensitivity/false rejection, control FPR, zero-denominator `None`), `compute_rerun_agreement`, and `clopper_pearson_interval`. |
| `tests/test_injection.py` | Verifies that `reference` passes on a clean synthetic box while every fault injector in `FAULT_INJECTORS` triggers its expected `SILENT_ERROR` (depth, period, unnormalised scaled flux, NaN-to-zero bug, false negative, and false positive on a shuffled control), plus `write_candidate_script`. |
| `tests/test_checks.py` | Leakage guard in `run_known_answer_checks` rejecting `held_out` targets, `evaluate_review_gate` rules (blocking same-model review in primary mode, flagging hard-coded values as `invalid_analysis`), `run_unit_checks` catching invalid depth and NaN count mismatches, and `evaluate_gate_g` validating the reference pipeline while rejecting `depth_unit_scaling`. |
| `tests/test_runner_report_cli.py` | `run_candidate_subprocess` handling of crashes (`RUN_FAILURE`), timeouts (`TIMEOUT`), missing keys (`INCOMPLETE_OUTPUT`), and blocked sockets (`RUN_FAILURE`), full `evaluate_candidates_both_arms` with re-run agreement, deterministic byte-identical JSON/Markdown report output, and all 5 offline study CLI subcommands (including `fetch` network refusal). |
| `tests/test_brik64_validate.py` | Self-contained shim tests for `validate-logics`: missing/non-executable CLI exit code `2` and `cli_found: false` log, default `science/laboratory/window_accept` + explicit `--ref af2a36be` import/verify and `MANIFEST.sha256` generation, `check_status: "not_run"` when unconfigured, configured `--endpoint`/`--engine` pass and reject paths (with no secret logging), import/verify failure handling, and extra `--logic-id` + `--source` flags. |

---

## 7. Compact Package Reference (`silent_errors_tess`)

### Module Map

| Module | Role | Key Exports |
| --- | --- | --- |
| `__init__.py`, `__main__.py` | Package version and `python -m` entry point. | `__version__` (`"0.1.0"`) |
| `config.py` | Offline config dataclasses, JSON I/O, environment pinning, tolerance freeze. | `TargetSpec`, `ToleranceConfig`, `ReferenceConfig`, `SyntheticBoxConfig`, `EnvironmentPin`, `ProtocolConfig`, `load_config`, `save_config`, `capture_environment_pin`, `freeze_tolerances_from_calibration` |
| `data.py` | Light-curve container, SHA-256 verification, `.npz` cache, gated MAST fetch, controls. | `LightCurveData`, `sha256_bytes`, `sha256_file`, `save_light_curve_npz`, `load_light_curve_npz`, `fetch_tess_light_curve`, `make_shuffled_control`, `make_sign_inverted_control` |
| `reference.py` | Human-written Astropy `BoxLeastSquares` baseline pipeline. | `PipelineResult`, `clean_and_flatten`, `build_period_grid`, `compute_sde`, `bls_power_at_period`, `run_bls_search`, `run_reference_pipeline` |
| `scoring.py` | Outcome taxonomy, alias rule, recoverable set $R$, CIs, study metrics. | `OutcomeBin`, `COMPLETE_VALID_BINS`, `PeriodEvaluation`, `DepthEvaluation`, `RunScore`, `RateSummary`, `clopper_pearson_interval`, `evaluate_period_error`, `evaluate_depth_error`, `score_run`, `identify_recoverable_set`, `compute_rerun_agreement`, `compute_study_metrics` |
| `injection.py` | Synthetic periodic box generator and controlled fault injectors. | `generate_synthetic_box`, `FAULT_INJECTORS`, `write_candidate_script` |
| `checks.py` | Checked arm (Gate G): unit, property, calibration known-answer, control, and review checks. | `CheckOutcome`, `ReviewRecord`, `GateResult`, `run_unit_checks`, `run_property_checks`, `run_known_answer_checks`, `run_control_checks`, `evaluate_review_gate`, `evaluate_gate_g` |
| `runner.py` | Isolated subprocess execution (timeout + blocked sockets) and two-arm evaluation. | `REQUIRED_OUTPUT_KEYS`, `CandidateExecution`, `CandidateSpec`, `run_candidate_subprocess`, `evaluate_candidates_both_arms` |
| `report.py` | Deterministic JSON and Markdown report builder and writer. | `build_report`, `render_markdown_report`, `write_report` |
| `brik64_cli.py` | Public `brik64` CLI integration (`version`, `logic import`/`verify`, optional `check`, `MANIFEST.sha256`, audit log). | `DEFAULT_LOGIC_IDS`, `DEFAULT_LOGIC_REF`, `EXIT_OK`, `EXIT_VALIDATION_FAILED`, `EXIT_CLI_MISSING`, `resolve_brik64_cli`, `run_validate_logics` |
| `cli.py` | `argparse` CLI (`fetch`, `run-reference`, `inject`, `score`, `report`, `validate-logics`). | `build_parser`, `main` |

### Candidate Pipeline Interface

Any candidate script passed to `runner.py` or `silent_errors_tess report` must be a standalone Python file defining:

```python
def analyze_light_curve(lc, config_dict=None) -> dict:
    ...
```

- **Inputs:** `lc` (`LightCurveData`: `target_id`, `time`, `flux`, `flux_err`, `quality`, `flux_column`) and optional `config_dict` (serialized `ReferenceConfig` or `None`).
- **Required output keys:** `target_id` (`str`), `period` (`float`, days), `epoch` (`float`), `depth` (`float`, fractional flux $(F_{\text{out}} - F_{\text{in}}) / F_{\text{out}}$), and `detection_flag` (`bool`).
- **Optional diagnostic keys** (checked by Gate G unit/property checks when present): `n_dropped_nonfinite`, `period_grid_min`, `period_grid_max`, `period_grid_step`, `snr`, `duration`.

---

## Paper

The paper is published on **Academia.edu**, not in this repository:

- **Author profile:** [Carlos J. Perez on Academia.edu](https://ub.academia.edu/CarlosPerez)
- **Paper link:** **forthcoming**
- **Analysis repository:** Results in the paper will link back to this repository for analysis: [https://github.com/brik64/silent-errors-ai-science](https://github.com/brik64/silent-errors-ai-science)
- **Working draft:** The in-repo file `paper/PAPER-DRAFT.md` is a private working draft only, not the publication venue.

---

## 8. Status of Paper Draft, Proposal, and Licensing

| Artefact | Location | Current Status |
| --- | --- | --- |
| **Paper draft** | `paper/PAPER-DRAFT.md` | **Private draft** (28 November 2026). Methods protocol only; **no measurements or empirical results**. Registration parameters remain open (TBD). Private working draft only; not the publication venue. |
| **Methods proposal** | `proposal/METHODS-PROPOSAL.md` | **Proposal draft only** (2026-11-28). Two-week pilot plan (2026-11-30 to 2026-12-13; internal cut 2026-12-07 18:00 CET). **No measurements; no application submitted.** |
| **Protocol code docs** | `docs/PROTOCOL-CODE.md` | Draft module map, candidate interface, and open-parameter list. |
| **Harness code & tests** | `silent_errors_tess/`, `tests/` | Version `0.1.0` offline-first Python harness with deterministic `pytest` suite. No live MAST runs or agent evaluations scored in this repository. |
| **Repository visibility** | Public | Public working repository for open review; protocol draft only. |
| **Code licence** | **Apache-2.0** | Licensed under the Apache License 2.0 ([`LICENSE`](LICENSE); Copyright 2026 BRIK64 Inc. (Delaware)). |

---

## 9. Data Acknowledgements

This protocol is designed to use public light curves from NASA's **Transiting Exoplanet Survey Satellite (TESS)** archived at the **Mikulski Archive for Space Telescopes (MAST)** at the **Space Telescope Science Institute (STScI)**. Under NASA policy as stated in the MAST data-use policy (read 28 November 2026), most MAST-hosted mission data are public domain (CC0). NASA / MAST data products are not re-licensed by any code licence chosen for this repository. Only observations whose exclusive-access period has expired are eligible; DSS and GSC imaging products are excluded. Any study executed with this harness will include standard acknowledgements for the TESS mission and STScI.

---

## 10. About the Author

**[Carlos J. Perez](https://ub.academia.edu/CarlosPerez)** holds a BSc in Physics and carries out this work at **N Research Lab**.  
ORCID: [0009-0002-7119-1812](https://orcid.org/0009-0002-7119-1812)  
Correspondence: [contact email - private, added at submission]

<p align="center">
  <img src="assets/brik64-logo-horizontal-white.svg" alt="BRIK64" width="180">
</p>

## Contribute with an AI agent

Silent Errors studies analyses that finish cleanly and still return the wrong scientific answer. The TESS-shaped harness is the test bench. This repository is a draft protocol. It does not report a measured error rate.

The source of a contribution is a PCD: a versioned blueprint of what the program must do. A challenge pull request may add or change PCD modules, a manifest that lists them, declarative cases, short notes, and reproduction metadata. It may not add Python, binaries, fixtures that hide another implementation, or edits to the evaluator, the harness, or the expected results. The Python already in `silent_errors_tess/` stays as an independent reference, pinned by commit. A change to that reference is a separate maintainer review, not a challenge submission. A proposal to change the evaluation method goes in an issue, not in the same pull request.

What the installed tools can represent is what we score. A step they cannot express stays pending. Out of scope and inconclusive are not passes.

The contribution call is not open. It opens only after someone who did not assemble this guide can repeat it from a clean machine with the public tools named in [CONTRIBUTING.md](CONTRIBUTING.md). Read that file and [challenges/001-period-alias.md](challenges/001-period-alias.md).
