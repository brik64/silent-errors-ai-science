<p align="center">
  <img src="brand/banner-v2.png" alt="AI Wrote the Science. It Passed. It Was Wrong.">
</p>

# AI Wrote the Science. It Passed. It Was Wrong.

A BRIK64 open project on silent errors in AI-written scientific analysis.

## The Problem

AI-written analysis code can run clean, pass its checks, and still produce a wrong scientific answer. No exception is raised and no test fails. The numbers look plausible, so nobody notices.

## Concrete Example (Illustrative)

![Illustrative light curve comparing a true 3.5-day period against a reported 7-day period](brand/example-illustrative.svg)

Consider a synthetic signal with a true period of 3.5 days. An analysis script reports 7 days and exits clean. Two evaluators disagree on whether the output is acceptable. In that situation, the science must decide. This example is illustrative only and is not an astronomical discovery.

## What This Project Does

- **Protocol**: Defines how silent errors are categorized and measured without hiding crashes or timeouts.
- **Offline harness**: Runs candidate analysis scripts in isolation against synthetic and pinned light-curve inputs.
- **Frozen seed**: Locks the starting Python package and its extracted Program Circuit Description (PCD) with SHA-256 hashes.
- **Two live tracks**: Opens independent pull-request tracks for Python and PCD logic under the same shared harness.

## Built on BRIK64

BRIK64 is Software Logic Evidence Infrastructure. It turns selected requirements and code into structured logic blueprints so teams can inspect critical rules and see what evidence is missing before release. This project uses the public `brik64 CLI v0.1.4` to extract the PCD logic of the frozen seed. See [brik64/brik64](https://github.com/brik64/brik64) and [docs.brik64.tech](https://docs.brik64.tech).

## How It Works

```mermaid
flowchart LR
    Seed["Frozen seed (Python + PCD)"] --> Py["Track: Python (PRs)"]
    Seed --> Pcd["Track: PCD logic (PRs)"]
    Py --> Compare["Later: the tracks are compared against the seed"]
    Pcd --> Compare
```

## Get Involved

1. **Read**: Review [CONTRIBUTING.md](CONTRIBUTING.md) and pick either the Python track or the PCD logic track.
2. **Run the harness**: Execute the offline test suite locally to verify your environment.
3. **Open a PR**: Submit your change inside your chosen track without editing the frozen seed or shared harness.

## Where to Go Next

| Resource | Purpose |
| --- | --- |
| [AGENTS.md](AGENTS.md) | Full operating instructions for AI agents and contributors |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Track rules and pull-request scope |
| [COMPARISON.md](COMPARISON.md) | How the two tracks are compared against the seed |
| [seed/SEED.md](seed/SEED.md) | Frozen seed manifest and SHA-256 hashes |
| [harness/README.md](harness/README.md) | Shared offline test harness usage |
| [brik64/brik64](https://github.com/brik64/brik64) | Public BRIK64 CLI repository and releases |
| [docs.brik64.tech](https://docs.brik64.tech) | BRIK64 documentation and PCD reference |

---

[![docs](https://img.shields.io/badge/docs-docs.brik64.tech-1D4ED8)](https://docs.brik64.tech)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0002--7119--1812-1D4ED8)](https://orcid.org/0009-0002-7119-1812)
[![license](https://img.shields.io/badge/license-Apache--2.0-1D4ED8)](LICENSE)

[Carlos J. Perez](https://ub.academia.edu/CarlosPerez) / N Research Lab / ORCID 0009-0002-7119-1812  
Licensed under the [Apache-2.0 License](LICENSE).
