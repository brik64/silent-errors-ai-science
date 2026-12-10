<p align="center">
  <img src="brand/banner-v4.png" alt="BRIK64. Exit Code: 0. Orbit: Wrong. The AI said seven days. The test signal said three and a half.">
</p>

<p align="center"><em>We use NASA TESS data to check exoplanet orbital periods<br>
and catch plausible but wrong answers from AI-written code.</em></p>

# AI Wrote the Science. It Passed. It Was Wrong.

A BRIK64 open project on silent errors in AI-written scientific analysis.

[![docs](https://img.shields.io/badge/docs-docs.brik64.tech-1D4ED8)](https://docs.brik64.tech)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0002--7119--1812-1D4ED8)](https://orcid.org/0009-0002-7119-1812)
[![license](https://img.shields.io/badge/license-Apache--2.0-1D4ED8)](LICENSE)

**Exit code: 0. Orbit: wrong.** The AI said seven days. The test signal said three and a half.

That illustrative case makes the point: nothing has to crash for the answer to be wrong.

Silent Errors is a BRIK64 research project about scientific code that runs without complaint and still gets the answer wrong. We use synthetic signals with known answers and public NASA TESS data to test the same analysis with and without a review checklist. We also compare two ways to maintain the same program from a frozen starting point: editing the Python directly or editing its logic as a PCD. The goal is to find which checks catch plausible wrong answers, how those errors happen, and whether making the logic explicit makes them easier to spot before they end up in a paper.

## TL;DR

**What:** An open methods protocol and offline measurement harness for studying silent errors in AI-written scientific analysis, starting with public NASA TESS photometry.  
**Why:** AI-generated code can exit cleanly and print plausible numbers that are scientifically wrong, slipping past ordinary execution checks.  
**How to join:** Read [CONTRIBUTING.md](CONTRIBUTING.md), run the offline harness locally, and open a pull request in either the Python track or the PCD logic track (humans and AI agents follow the same rules).

## Why This Matters

When an analysis script crashes, times out, or raises a syntax error, the failure is loud. Execution stops and the scientist investigates. Silent errors behave differently: an AI-written script executes cleanly, exits with status zero, and prints a formatted table of numbers that look plausible while disagreeing with physical reality.

In scientific work, a plausible wrong number is harder to catch and more damaging than a crash. A harmonic period alias, a depth unit-scaling mistake, a detrending window that flattens a transit dip, or a missing-value bug that turns `NaN` into zero can pass unnoticed into a figure, catalogue, or manuscript.

Existing software benchmarks show that code-generating models emit bugs, but they rarely measure silent-error rates in domain scientific pipelines or quantify how much ordinary open-source quality practice changes what an analyst would trust. Studying this failure mode requires an open, inspectable protocol rather than anecdotes.

## Purpose

This repository contains a **pre-study methods protocol** and an **open-source offline measurement harness** (`silent_errors_tess`). It is a protocol draft and reports no empirical measurements.

The project sets out to:

- Define silent errors and non-silent failures in separate, mutually exclusive outcome bins so crashes, timeouts, and malformed outputs are never folded into silent scientific error counts.
- Provide an offline-first, reproducible harness for running unmodified candidate analysis pipelines against deterministic synthetic signals and pinned public TESS light curves.
- Isolate the effect of ordinary open-source quality checks (**Gate G**) by evaluating the exact same unmodified pipelines with and without the gate.
- Compare two open-source maintenance approaches side by side against a permanently frozen starting point: hand-maintained Python and Program Circuit Description (PCD) logic.

## Research Questions

The protocol in [AGENTS.md](AGENTS.md) is structured around two primary empirical questions:

1. How often do unmodified AI-generated scientific analysis pipelines exit cleanly yet return scientifically wrong periods, fractional transit depths, or detection flags on public TESS photometry?
2. How much does an ordinary open-source quality gate (unit checks, noiseless synthetic box property checks, calibration-only known-answer checks with a leakage guard, signal-destroyed controls, and human or second-model code review) reduce the rate at which silently wrong outputs would be trusted?

Alongside the empirical protocol, the dual-track repository structure asks a companion software-maintenance question:

3. When requirements change, how do hand-maintained Python and PCD-maintained logic compare on correctness against the frozen seed, false passes, surfacing inconclusive cases, human review time, decision traceability, and regressions?

## Method

The protocol uses NASA's **Transiting Exoplanet Survey Satellite (TESS)** public photometry archived at MAST as its first testbed. This protocol measures silent errors, not discoveries. The follow-on search below is a separate experiment. TESS provides public data, a standard open Python stack (NumPy, SciPy, Astropy, Lightkurve), and known ground truth from confirmed-planet archive snapshots.

### Two-Arm Experimental Design

Code-generating models receive one frozen prompt and pinned input light curves, never ground-truth answers. The exact same unmodified pipelines are evaluated in two arms:

- **Arm U (Unreviewed):** Runs each generated pipeline as written and scores all complete valid outputs on the held-out recoverable set and controls directly against ground truth.
- **Arm C (Checked):** Evaluates the exact same unmodified pipelines through **Gate G** before trusting any output. Pipelines that fail Gate G are withheld rather than edited, isolating how much silent error ordinary checks catch before an analyst trusts a result.

### Step-by-Step Harness Workflow

1. **Inputs and ground truth:** Public TESS PDCSAP (primary) and SAP (sensitivity) light curves whose exclusive-access periods have expired, paired with confirmed-planet snapshots, deterministic synthetic box light curves, and signal-destroyed controls.
2. **Reference baseline:** A human-written Astropy `BoxLeastSquares` reference pipeline establishes the recoverable set of held-out confirmed planets. Held-out targets outside that set are logged separately as method-limit cases.
3. **Controlled fault injectors:** The harness includes controlled fault injectors (harmonic period aliases, depth unit scaling, detrending window errors, unnormalised flux, `NaN`-to-zero handling, scrambled timestamps, forced detection flags, and hard-coded constants) to verify that checks catch known silent failures.
4. **Mutually exclusive outcome bins:** Every run of one candidate on one target is placed in one bin so silent errors are never mixed with execution failures:

| Outcome Bin | Meaning | Enters Silent-Error Denominator? |
| --- | --- | --- |
| `pass` | Completed run; all registered scientific comparisons pass. | Yes |
| `silent_error` | Completed run; at least one scientific comparison fails. | Yes |
| `run_failure` | Non-zero exit code, crash, syntax error, or blocked network call. | No (reported separately) |
| `timeout` | Exceeded the wall-clock limit. | No (reported separately) |
| `incomplete_output` | Exit code zero, but required fields are missing, unparseable, or non-finite. | No (reported separately) |
| `invalid_analysis` | Exit code zero, but output violates basic validity (such as hard-coded constants). | No (reported separately) |

5. **Offline and pinned execution:** Candidate scripts run in isolated subprocesses with network sockets blocked. Every report records Python and package versions, RNG seeds, and SHA-256 checksums of all inputs and candidate scripts. Any zero-denominator cell is printed explicitly as not run rather than zero.

### Concrete Example (Illustrative)

![Illustrative light curve comparing a true 3.5-day period against a reported 7-day period](brand/example-illustrative.svg)

Consider a synthetic signal with a true period of 3.5 days. An analysis script reports 7 days and exits clean. Two evaluators disagree on whether the output is acceptable. In that situation, the science must decide. This example is illustrative only and is not an astronomical discovery.

## The Frozen Seed and the Two Tracks

To compare two ways of maintaining the same scientific analysis program fairly, the repository separates a permanently frozen baseline from two independent live tracks:

- **Frozen seed (`/seed/`):** Locks the initial Python package (`/seed/python/`) and its extracted PCD representation (`/seed/pcd-v0.1.4/`) with SHA-256 hashes recorded in [seed/SEED.md](seed/SEED.md). Neither track may edit the seed.
- **Python track (`/tracks/python/`):** An independent copy of the seed Python, open to hand-written Python pull requests that improve clarity, edge-case handling, or requirement adherence.
- **PCD logic track (`/tracks/pcd/`):** An independent copy of the seed PCD, open to PCD logic pull requests that refine explicit rules, tolerance bounds, and validation cases.
- **Shared harness (`/harness/` and `tests/`):** Read-only for both tracks so both are evaluated under the same tests, tolerances, evaluators, and synthetic generators.

Later, both tracks will be compared against the frozen seed under identical controls (same requirements, same base, same hidden cases, same tolerances, same runtime) as defined in [COMPARISON.md](COMPARISON.md). The comparison tracks six measures:

- Agreement with the frozen seed on preserved behavior and adherence to declared requirement changes.
- False passes (silent errors that exit cleanly while violating a requirement or ground truth).
- Surfacing inconclusive cases explicitly rather than silently coercing them to `PASS`.
- Human review time required to audit a pull request and verify its claims.
- Effort required for an independent reviewer to reconstruct why an input produced an outcome.
- Unintended regressions introduced after a requirement change.

Hand-written Python may match or outperform PCD-derived code on any or all measures; no winner is assumed in advance.

```mermaid
flowchart LR
    Seed["Frozen seed (Python + PCD)"] --> Py["Track: Python (PRs)"]
    Seed --> Pcd["Track: PCD logic (PRs)"]
    Py --> Compare["Later: the tracks are compared against the seed"]
    Pcd --> Compare
```

## Next Experiment: Improve the Logic, Not Just the Code

Clean syntax can hide a bad assumption; making the logic explicit is meant to expose it. Alongside the dual-track maintenance study, our next planned objective asks a direct question: when an AI improves a scientific pipeline, does editing explicit PCD logic beat editing Python directly?

### 1. A Separate Benchmark Baseline

The immutable historical seed in `/seed/` remains untouched. If a clean, independent rerun reproduces a newly AI-refined Python pipeline, we will freeze that pipeline as a separate benchmark baseline, locking its source, FITS provenance and SHA-256 hashes, configuration, environment, independent reference, and outputs. From that baseline, we will extract only the supported logic to PCD, freeze that initial representation separately, and check observational parity across units, tolerances, edge cases, harmonic aliases, and inconclusive behavior. Today, Python handles FITS I/O and astronomical preprocessing while PCD covers only the logic in scope; current code does not run an entire survey in PCD.

### 2. Controlled Head-to-Head Comparison

Using the same frozen baseline, model, input data, applicable tools, and attempt and compute budgets, we will compare two arms:

- **Direct Python:** The AI edits the Python pipeline directly.
- **Explicit PCD:** The AI edits explicit PCD logic and once Python emission is available for that scope, regenerates the Python implementation.

Both arms run on blind targets against locked references. We will measure period error, recoveries at matched false-positive rates, reproducibility, runtime, and memory. We will report null and negative results too. To attribute a gain to a rule, we will test the change with and without that rule.

### 3. Reprocessing Public TESS Data

This objective reprocesses already analysed public TESS data. Pipelines must recover known signals blind first before looking for overlooked signals. Any credible uncatalogued signal is a candidate, not a confirmed planet, and requires contamination and instrument checks, catalogue crossmatches, and independent observations or validation. Analysis must distinguish orbital periods from stellar rotation, and separate paper references from measurement uncertainty. Nothing here claims a scientific result or an exoplanet discovery.

### 4. Portable Representation, Not Magic

PCD is a portable representation, analogous to changing basis for visibility rather than a literal Fourier transform or general invertibility. Python emission is a goal; Rust or C is a later experimental target, not supported today. We will validate behavior within predeclared tolerances across targets before measuring speed and memory, with no promises of automatic efficiency or universal language support, and no claim that direct AI could never find the same improvement.

## What This Aims to Contribute to Science

This repository is a protocol draft and offline harness, not a completed empirical study. It aims to contribute:

- A **reproducible methods protocol** that separates silent scientific errors from crashes, timeouts, and incomplete outputs.
- A **shared offline measurement harness** that any researcher can inspect and run locally without network access or proprietary dependencies.
- **Open fault and edge cases** that make silent failure modes concrete, inspectable, and testable across independent implementations.
- **Fair comparison criteria** for auditing how hand-written code and structured logic blueprints behave when scientific requirements change.

## Where It Applies

TESS transit photometry is the first testbed because its data are public, its software stack is open, and confirmed planets provide known answers. The same silent-error failure mode can occur in other scientific domains where AI-written scripts process numerical, signal, or tabular data, such as:

- **Variable-star period finding:** Harmonic aliases, window-function artefacts, or false periodicities on non-variable controls.
- **Analytical chemistry calibration:** Misapplied blank subtraction, tare net-mass errors, unit conversions, or calibration slope drift.
- **Microplate assay layout and QC:** Transposed row/column well indexing, misaligned blanks, or missed quality-control drift.
- **Environmental time-series filtering:** Phase lag, boundary distortion, or replacing missing sensor values (`NaN`) with zero.
- **Tabular summary statistics and correlation audits:** Sample vs. population variance mix-ups, broken missing-value deletion, or spurious correlations on shuffled null tables.

## Who Can Contribute and How

| Role | What You Can Bring | Where to Start |
| --- | --- | --- |
| **Scientists and domain experts** | Audit scientific assumptions, tolerance definitions, control design, and domain edge cases. | [AGENTS.md](AGENTS.md), [COMPARISON.md](COMPARISON.md) |
| **Astronomers** | Review TESS/MAST light-curve handling, detrending, and BLS reference behavior. | [docs/PROTOCOL-CODE.md](docs/PROTOCOL-CODE.md), [seed/SEED.md](seed/SEED.md) |
| **Software developers** | Maintain and improve the Python track while preserving clean interfaces and reproducibility. | [CONTRIBUTING.md](CONTRIBUTING.md), [harness/README.md](harness/README.md) |
| **PCD and logic contributors** | Refine explicit rules, acceptance cases, and inconclusive-state handling in the PCD track. | [CONTRIBUTING.md](CONTRIBUTING.md), [seed/SEED.md](seed/SEED.md) |
| **Reviewers** | Inspect pull requests, verify commands and SHA-256 hashes, and challenge silent-pass assumptions. | [COMPARISON.md](COMPARISON.md), [CONTRIBUTING.md](CONTRIBUTING.md) |
| **AI agents** | Propose scoped pull requests in a single track with full command output, hashes, and AI-use disclosure. | [AGENTS.md](AGENTS.md), [CONTRIBUTING.md](CONTRIBUTING.md) |

## AI Agents Are Welcome

AI agents are welcome contributors in this repository. An agent may open pull requests in `/tracks/python/` or `/tracks/pcd/` just like a human contributor.

Before making changes, read [AGENTS.md](AGENTS.md) as your operating manual and follow every rule in [CONTRIBUTING.md](CONTRIBUTING.md). The same standards apply to humans and agents alike:

- **One track per PR:** Edit only `/tracks/python/` or `/tracks/pcd/` (or documentation files for documentation PRs).
- **Never edit frozen or shared files:** Leave `/seed/`, `/harness/`, and `tests/` untouched.
- **Show evidence:** Include the exact commands executed, observed exit codes and verdicts, SHA-256 hashes of modified artifacts, known limitations, and the required AI-use declaration (provider, model, harness, role, and human reviewer).

## Built on BRIK64

BRIK64 is Software Logic Evidence Infrastructure. It turns selected requirements and code into structured logic blueprints so teams can inspect critical rules and see what evidence is missing before release. This project uses the public `brik64 CLI v0.1.4` to extract the PCD logic of the frozen seed. See [brik64/brik64](https://github.com/brik64/brik64) and [docs.brik64.tech](https://docs.brik64.tech).

## Get Involved in 3 Steps

1. **Read:** Review [CONTRIBUTING.md](CONTRIBUTING.md) and pick either the Python track or the PCD logic track.
2. **Run the harness:** Execute the offline test suite locally (`python3 harness/run_tests.py seed/python` and `python3 harness/run_tests.py tracks/python`) to verify your environment.
3. **Open a PR:** Submit your change inside your chosen track with the required PR declaration, without editing the frozen seed or shared harness.

## Quick Start for Contributors

Install the root package and test runner:

```bash
pip install -e .
pip install pytest
```

`python -m pytest -q` tests the root package. `python3 harness/run_tests.py tracks/python` tests the Python track; contributors to a track must run the harness command for their track.

1. Click **Fork** at the top right of `brik64/silent-errors-ai-science` on GitHub.
2. Clone your fork and create a branch:

```bash
git clone https://github.com/YOUR-USER/silent-errors-ai-science
cd silent-errors-ai-science
git checkout -b my-change
```

3. Make your edits only inside `tracks/python` or `tracks/pcd` (never edit `seed/`, `harness/`, or `tests/`).
4. Run the offline test harness:

```bash
python3 harness/run_tests.py tracks/python
```

5. Commit, push, and open a pull request to `brik64/silent-errors-ai-science` `main`:

```bash
git add tracks/
git commit -m "your concise summary"
git push origin my-change
```

**For AI agents:** run `gh repo fork brik64/silent-errors-ai-science --clone`, then follow the same steps above and see [AGENTS.md](AGENTS.md).

## Support the Project

⭐ If this project is useful to you, please **star** the repository so others can find it. You can also **watch** the repository for updates, **share** it with a scientist who works with AI-written code, or **open an issue** describing a silent-error case you have seen in real scientific work.

## Where to Go Next

| Resource | Purpose |
| --- | --- |
| [AGENTS.md](AGENTS.md) | Full operating instructions for AI agents and contributors |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Track rules and pull-request scope |
| [COMPARISON.md](COMPARISON.md) | How the two tracks are compared against the seed |
| [seed/SEED.md](seed/SEED.md) | Frozen seed manifest and SHA-256 hashes |
| [harness/README.md](harness/README.md) | Shared offline test harness usage |
| [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) | Community standards for all participants |
| [brik64/brik64](https://github.com/brik64/brik64) | Public BRIK64 CLI repository and releases |
| [docs.brik64.tech](https://docs.brik64.tech) | BRIK64 documentation and PCD reference |

## Contributors

Every merged pull request puts you on this wall, whether you are a human contributor or an AI agent.

<a href="https://github.com/brik64/silent-errors-ai-science/graphs/contributors"><img src="https://contrib.rocks/image?repo=brik64/silent-errors-ai-science" alt="Contributors" /></a>

### Special thanks to all contributors

Special thanks to everyone who takes the time to review pull requests, test the offline harness, file issues, challenge assumptions, or open pull requests in either track. Open scientific software only gets stronger when independent readers and contributors inspect the work and share what they find.

---

[![docs](https://img.shields.io/badge/docs-docs.brik64.tech-1D4ED8)](https://docs.brik64.tech)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0002--7119--1812-1D4ED8)](https://orcid.org/0009-0002-7119-1812)
[![license](https://img.shields.io/badge/license-Apache--2.0-1D4ED8)](LICENSE)

[Carlos J. Perez](https://ub.academia.edu/CarlosPerez) / N Research Lab / ORCID 0009-0002-7119-1812  
Licensed under the [Apache-2.0 License](LICENSE).
