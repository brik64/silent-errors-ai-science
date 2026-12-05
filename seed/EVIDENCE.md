# Seed Extraction Evidence (`/seed/EVIDENCE.md`)

## Purpose

Establish the frozen seed (`/seed/python/` and `/seed/pcd-v0.1.4/`) and the two independent live tracks (`/tracks/python/` and `/tracks/pcd/`) on top of the existing `silent_errors_tess` repository, using BRIK64 CLI `0.1.4` and the 5 skills from `brik64/skills`.

## Base and Environment

- **Base SHA (`brik64/silent-errors-ai-science` `main`):** `c65941990415987e068d213d0c0ecf2ce23fa493`
- **OS:** macOS `27.2.1` (`Darwin 27.2.0 arm64`)
- **Python (test runner via `uv`):** `3.12.13` (`pytest 9.2.0`)
- **Node.js (used for CLI install/run):** `v26.13.0`
- **BRIK64 CLI:** `0.1.4` (`engine: hosted https://check.brik64.tech`, `key_source: builtin`, `builtin_key: public-v014`)
  - Installer `install.sh` SHA-256: `a6516af0cf300bc55e1e3dada3229a820c875a08963bb1289b1eab1e16a45827`
  - Tarball `brik64-cli-v0.1.4-darwin-arm64.tar.gz` SHA-256: `bb238e4e21cb209027c4193c4871362277f26a6679f1e9eaf8ae5aeed244f730`
- **BRIK64 skills SHA (`brik64/skills` `main`):** `71d4bdeb9c3bdc5c6672f0f008c886ab9ca4eea1`

## Commands Executed

```bash
brik64 version --json
brik64 blueprint seed/python --out seed/pcd-v0.1.4/blueprint --mermaid --json
brik64 validate --suite seed/pcd-v0.1.4/validation-suite.json --lang en --out seed/pcd-v0.1.4/validation --root . --json --force
uv run --python 3.12 --with pytest --with numpy --with scipy --with astropy python3 harness/run_tests.py seed/python -v
uv run --python 3.12 --with pytest --with numpy --with scipy --with astropy python3 harness/run_tests.py tracks/python -v
```

## Observed Results

- **`brik64 blueprint seed/python`:** Exit `0`. Mode `inspection_draft`. Scanned `13` files (`12` Python, `1` JSON), identified `56` decision candidates. Wrote `BRIK64_BLUEPRINT_PLAN.md`, `architecture-map.mmd`, `blueprint-report.json`, `operation-coverage.json`, `pcd-inventory.csv` in `seed/pcd-v0.1.4/blueprint/`.
- **`brik64 validate --suite seed/pcd-v0.1.4/validation-suite.json`:** Exit `3` (`verdict: INCONCLUSIVE`, `5/5` cases `INCONCLUSIVE` with `reason: engine_unavailable`, `source_unchanged: true`). Single-case check returned exit `5` (`engine_unavailable`). This is a hosted service unavailability / transport outcome, **not** a `PASS` or `REJECT` verdict. Wrote `BLUEPRINT.md`, `blueprint.json`, `handoff.json`, `receipts.json`, and `cases/*.pcd` in `seed/pcd-v0.1.4/validation/`.
- **Test suite (`pytest`):** All `33` existing tests pass against `/seed/python` and `/tracks/python` via `harness/run_tests.py`.

## SHA-256 of Seed Files and Blueprint Artifacts

All SHA-256 digests for `/seed/python/` and `/seed/pcd-v0.1.4/` (including `blueprint/` and `validation/` artifacts) are recorded in [SEED.md](SEED.md).

Key Blueprint digests:
- `seed/pcd-v0.1.4/blueprint/BRIK64_BLUEPRINT_PLAN.md`: `1d09865c8ceca46e6ce822e6e8016d5830f006fd7f86f10592298885f09d428e`
- `seed/pcd-v0.1.4/blueprint/blueprint-report.json`: `708ee29b2961f1b1341831d06116dc71a0c10624e733d2af035321bc378b3d04`
- `seed/pcd-v0.1.4/validation/BLUEPRINT.md`: `8dbf54a47c205d729d25bcf08fd52b32ba6971c8bb0e1b3e23aeea582ba3364a`
- `seed/pcd-v0.1.4/validation/blueprint.json`: `827c066b811f4568e159bb6c3d177fcf0389b9bd9c1ac331f8477beb9f9fc699`

## Four Separate Questions

### A. Does the seed PCD represent the seed Python's logic?
**Partially, for bounded integer decision gates only.** The 6 `.pcd` files in `/seed/pcd-v0.1.4/` represent the discrete control-flow gates from `protocol_defaults.json`, `injection.py`, `reference.py`, `scoring.py`, and `checks.py` using fixed-point integer scaling (milli-days and ppm). That fixed-point scaling is an **unverified translation** of Python `float64` arithmetic. Floating-point signal processing (`BoxLeastSquares`, `savgol_filter`), exact binomial intervals (`clopper_pearson_interval`), array operations, and I/O are **not** represented in PCD and are declared out-of-scope in `/seed/pcd-v0.1.4/index.md`.

### B. Does that logic satisfy an independent expected value?
**Not yet verified by the hosted validator (`INCONCLUSIVE / engine_unavailable`).** The validation suite `seed/pcd-v0.1.4/validation-suite.json` encodes an independent expectation for `scoring_period_alias` (including the 3.5-day transit with a 7.0-day candidate under `strict` vs `harmonic_set`), but `https://check.brik64.tech` returned `engine_unavailable` (exit `3` in suite mode, exit `5` in single-case mode). No `PASS` or `REJECT` verdict was produced by the hosted service.

### C. Does derived code preserve behavior?
**Not yet: the engine does not emit Python here.** No code was generated from PCD in this step.

### D. Can a third party repeat it?
**Partially.** A third party can clone this repository, verify all SHA-256 hashes in `/seed/SEED.md`, run `pytest` via `harness/run_tests.py` against `/seed/python` and `/tracks/python`, and run `brik64 blueprint` locally with BRIK64 CLI `0.1.4` and Node.js `>= 24`. However:
1. `github.com/brik64/brik64-logic` returns HTTP `404` publicly, so any workflow requiring `brik64 logic` catalog lookup or verification cannot be repeated by an external party without access to that repository.
2. Hosted `brik64 validate` depends on `https://check.brik64.tech` being reachable and returning verdicts rather than `engine_unavailable`.

## Unknowns and Limitations

- Whether `https://check.brik64.tech` will return `PASS`/`REJECT` for the 5 cases in `seed/pcd-v0.1.4/validation-suite.json` when the hosted service is operational.
- Floating-point rounding differences between Python `float64` and fixed-point integer milli-day/ppm scaling near tolerance boundaries.

## AI Disclosure

- **Harness:** Antigravity `agy 1.5.23`
- **Model:** Gemini 4 Neon (effort: low)
- **Model role:** Extracted seed PCD files, created repository layout and harness adapter, executed local CLI and test commands, and drafted documentation and evidence.
- **Human reviewer:** Charlie (explicit GO given 5-dic-2026)
