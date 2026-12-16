<p align="center">
  <img src="brand/banner-wasp-18b.jpg" alt="BRIK64. Exit code: 0. Orbit: wrong. The AI said seven days. The test signal said three and a half. Artist’s impression of WASP-18 b with its host star in the distance.">
</p>

<p align="center"><em>We use NASA TESS data to check exoplanet orbital periods<br>
and catch plausible but wrong answers from AI-written code.</em></p>

# AI Wrote the Science. It Passed. It Was Wrong.

A BRIK64 open project on silent errors in AI-written scientific analysis.

[![docs](https://img.shields.io/badge/docs-docs.brik64.tech-1D4ED8)](https://docs.brik64.tech)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0002--7119--1812-1D4ED8)](https://orcid.org/0009-0002-7119-1812)
[![license](https://img.shields.io/badge/license-Apache--2.0-1D4ED8)](LICENSE)

**Exit code: 0. Orbit: wrong.** The AI said seven days. The test signal said three and a half.

**[Inspect the five checks](docs/evidence/period-alias-cli-016/)** · Four matched. One deliberately wrong expectation was rejected. The audited Python file kept the same SHA-256 digest.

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

This repository contains a **pre-study methods protocol** and an **open-source offline measurement harness** (`silent_errors_tess`). The study is not complete. The [TESS case study](#tess-case-study-wasp-18-b) shows baseline parity checks, not results from the main controlled study.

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

The protocol uses NASA's **Transiting Exoplanet Survey Satellite (TESS)** public photometry archived at MAST as its first testbed. The primary benchmark is not an exoplanet search. TESS provides public data, a standard open Python stack (NumPy, SciPy, Astropy, Lightkurve), and catalogued measurements, with uncertainty, from confirmed-planet archive snapshots.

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

5. **Offline and pinned execution:** Candidate scripts run in separate subprocesses. The runner blocks common Python networking calls by default; this is not operating-system network isolation or a security sandbox. Reports record the Python and dependency versions, the configured seed, and SHA-256 checksums for the supplied inputs and candidate scripts. Any zero-denominator cell is printed explicitly as not run rather than zero.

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

## TESS Case Study: WASP-18 b

NASA's Transiting Exoplanet Survey Satellite (TESS) measures how stars brighten and dim. When a planet crosses in front of its star, the light dips. If those dips repeat, their spacing tells us how long the planet takes to orbit. We use public observations of [WASP-18 b](https://exoplanetarchive.ipac.caltech.edu/overview/WASP-18b), a known planet with an orbit of about 22 hours and 36 minutes, as a control. The analysis gets the light measurements, not the answer.

![Artist's impression of WASP-18 b near its star, with the planet’s orbital period, mass, radius, density, and discovery details](docs/figures/wasp-18b-host-and-catalog.jpg)

*Artist’s impression, not a telescope image or a scale model. Physical parameters are from [Cortés-Zuleta et al. (2020)](https://arxiv.org/abs/2001.11112), not from this benchmark.*

![Animated artist’s impression of WASP-18 b crossing in front of its host star HD 10069 from left to right](docs/figures/wasp-18b-transit.gif)

*WASP-18 b in transit. This illustration compresses time and shows the viewing geometry, not telescope footage or a fitted orbit. [View the still illustration](docs/figures/wasp-18b-transit-illustration.jpg).*

- **Discovery:** [Coel Hellier and the SuperWASP team, 2009](https://doi.org/10.1038/nature08245). The planet was found through transits, with radial-velocity follow-up to constrain its mass.
- **Look it up:** [NASA planet profile](https://science.nasa.gov/exoplanet-catalog/wasp-18-b/) · [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/overview/WASP-18) · [TESS public data at MAST](https://archive.stsci.edu/missions-and-data/tess/). Host star: **HD 10069**. TESS target: **TIC 100100827**.
- **Data credit:** We thank NASA’s TESS mission and Science Processing Operations Center (SPOC) for the public light curves, and the Mikulski Archive for Space Telescopes (MAST) at STScI for archiving and distributing them.

### The TESS baseline

We use [public TESS/SPOC light curves for TIC 100100827](docs/TESS-LIVE-AUDIT.md) and a frozen [Astropy Box Least Squares](https://docs.astropy.org/en/stable/timeseries/bls.html) reference. Each sector is a different observing window of the same star. A search scores 2,000 trial orbital periods per sector, not 2,000 planets.

![Sector 3 TESS brightness over time, overlapping Astropy and BRIK64 CLI research periodograms, and the phase-folded transit](docs/figures/tess-wasp18b-baseline-en.png)

| Sector | Trial periods compared | Best trial period in both runs |
| --- | ---: | ---: |
| 2 | 2,000 | 0.942520952 days |
| 3 | 2,000 | 0.943315773 days |
| 29 | 2,000 | 0.940944219 days |

In this bounded laboratory comparison, the BRIK64 CLI research benchmark matched Astropy bit for bit on trial period, BLS power, transit depth, transit duration, and transit time across these 6,000 trials. The table shows the best points on a fixed grid, not refined estimates of the planet’s orbital period. The image shows only sector 3. [Download the dated evidence and verify the exported comparison](docs/evidence/wasp-18b-2026-12-13/README.md) with `python3 harness/verify_tess_baseline.py`. This checks the deposited results; it does not rerun the analysis from FITS.

**BRIK64 CLI scope.** The released CLI can audit supported logic. The figures show pre-release laboratory results, not a run with the released CLI. The v0.1.6 goal is to translate the complete pinned Python analysis to monomers and reproduce it from the real FITS files without running the original Python code. Agreement with the frozen baseline does not establish better astronomical accuracy or a new discovery.

**v0.2.0 goal: measure what changes when we edit the logic directly.** Starting from the same frozen baseline, one track edits Python; the other edits a Program Circuit Description (PCD), an explicit representation of the logic, then generates runnable code from that description. We plan to compare both with the same observations, compute and AI budget, including data held back from development:

- **Engineering:** Can either track catch more silent errors, such as reporting twice the true period, or match the result with less time, memory, or AI usage?
- **Measurement:** Can either track recover known periods or weaker transits more reliably on data it has not seen? Better analysis does not change the telescope's measurements.
- **Exploration:** If a repeatable, previously unreported signal survives checks for instrumental noise, stellar activity, and eclipsing binaries, it may warrant independent follow-up. It is not a planet discovery.

The two-track study can be informative even if neither track wins. Discovery is not a release requirement. For the public workflow, see the [pinned TESS inputs](docs/TESS-LIVE-AUDIT.md) and [contributor guide](CONTRIBUTING.md). The released CLI checks bounded PCD cases; it cannot regenerate the lab results from FITS.

## Reproduce the period decision

A 3.5-day signal can leave a convincing peak at seven days. The strict comparison rejects that alias. The harmonic comparison allows it. Changing which answer counts as correct changes the verdict even when the circuit stays identical.

Run the following from the repository root with [BRIK64 CLI v0.1.9](https://github.com/brik64/brik64/releases/tag/v0.1.9) or a compatible later version. Choose a new directory for each run.

```sh
brik64 extract . --out ../period-review
brik64 extract . --validate --out ../period-check
```

The first command reads the Python source locally. The second sends closed PCDs and expected integers for hosted validation. The intentional disagreement gives four PASS results, one REJECT and exit code 1. Inspect the case identities before interpreting the exit code. The [release ledger](docs/RELEASE-COMPARISON.md) records the exact boundary of this experiment.

## Audit with BRIK64 CLI

`Audit my project with brik64.tech` starts the [public validate-first workflow](https://brik64.tech/agents/audit.md) with the [signed CLI](https://github.com/brik64/brik64/releases/tag/v0.1.9). For real observations and separate results for the Python and PCD tracks, start with [the pinned TESS inputs and scope](docs/TESS-LIVE-AUDIT.md). The v0.1.4 seed remains unchanged.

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
2. **Validate your track:** Use the [shared validation guide](harness/README.md) for the offline Python suites or the bounded PCD CLI suite.
3. **Open a PR:** Submit your change inside your chosen track with the required PR declaration, without editing the frozen seed or shared harness.

## Quick Start for Contributors

Install the root package and test runner:

```bash
pip install -e .
pip install pytest
```

`python -m pytest -q` tests the root package. The [shared validation guide](harness/README.md) gives separate commands for checking the frozen Python seed, the live Python track, and the bounded PCD cases.

1. Click **Fork** at the top right of `brik64/silent-errors-ai-science` on GitHub.
2. Clone your fork and create a branch:

```bash
git clone https://github.com/YOUR-USER/silent-errors-ai-science
cd silent-errors-ai-science
git checkout -b my-change
```

3. Make your edits only inside `tracks/python` or `tracks/pcd` (never edit `seed/`, `harness/`, or `tests/`).
4. Run the appropriate command in the [shared validation guide](harness/README.md). Python tests run offline after setup. Hosted PCD validation is a separate step, and an inconclusive verdict does not count as a pass.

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

The contributor wall reflects the commit attribution reported by GitHub. Human and AI-assisted contributions follow the same disclosure rules.

<a href="https://github.com/brik64/silent-errors-ai-science/graphs/contributors"><img src="https://contrib.rocks/image?repo=brik64/silent-errors-ai-science" alt="Contributors" /></a>

### Special thanks to all contributors

Special thanks to everyone who takes the time to review pull requests, test the offline harness, file issues, challenge assumptions, or open pull requests in either track. Open scientific software only gets stronger when independent readers and contributors inspect the work and share what they find.

---

[![docs](https://img.shields.io/badge/docs-docs.brik64.tech-1D4ED8)](https://docs.brik64.tech)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0002--7119--1812-1D4ED8)](https://orcid.org/0009-0002-7119-1812)
[![license](https://img.shields.io/badge/license-Apache--2.0-1D4ED8)](LICENSE)

[Carlos J. Perez](https://ub.academia.edu/CarlosPerez) / N Research Lab / ORCID 0009-0002-7119-1812  
Licensed under the [Apache-2.0 License](LICENSE).
