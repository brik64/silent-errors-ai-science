# Open Research Methodology Template (BRIK64)

A reusable repository structure and README skeleton for open scientific and engineering studies built with the public BRIK64 methodology (`brik64-cli`, `brik64-logic`, `brik64/skills`, and `https://docs.brik64.tech`).

> **Note on current public tooling:** As of `brik64-cli` `main` (`a238881`) and `brik64-logic` `main` (`af2a36be`), `brik64/skills` on `main` contains only `.gitignore` and `README.md` (no `SKILL.md` files yet). Until skill files are published there, studies rely on the CLI, the logic library, and `https://docs.brik64.tech`, while keeping `brik64/skills` listed as a declared dependency.

---

## 1. Recommended Repository Layout

```text
<study-repo>/
├── README.md                  # Study overview, methodology, and peer-review reproduction guide
├── pyproject.toml             # (or equivalent manifest) pinned dependencies and test runner
├── assets/
│   └── brik64-logo-horizontal-white.svg # Official BRIK64 horizontal mark (white + blue, alpha; copied verbatim, never redrawn)
├── brand/
│   ├── banner.png             # 1500x500 header banner rendered from the study artwork
│   └── make_banner.py         # Reusable banner renderer (Pillow + rsvg-convert for SVG + Inter Tight / DejaVu fallback)
├── data/                      # Pinned configs, target/input manifests, and SHA256SUMS (no raw unpinned dumps)
│   ├── protocol_config.frozen.json
│   ├── targets_pin.json
│   └── SHA256SUMS
├── logics/                    # Imported .pcd files from brik64-logic + commit/hash manifest
│   ├── <logic_name>.pcd
│   └── MANIFEST.sha256
├── logs/                      # Machine-readable verification and run logs
│   ├── environment_pin.json
│   ├── brik64_verify.json
│   ├── brik64_check.json
│   └── harness_run.log
├── reports/                   # Deterministic study outputs (JSON + Markdown)
│   ├── <stem>.json
│   └── <stem>.md
├── <package_or_src>/          # Offline-first measurement harness and reference implementation
├── tests/                     # Deterministic offline test suite
├── docs/                      # Protocol details, schemas, and open parameters
└── paper/                     # Optional working manuscript draft (clearly marked as draft)
```

Add local download caches (for example `.cache/`, `data_cache/`, large raw binary archives) to `.gitignore` so unpinned raw downloads are never committed.

---

## 2. README Skeleton

Copy and adapt the following structure for each new study repository:

```markdown
<p align="center">
  <img src="brand/banner.png" alt="<One-line description of what this study does and what it is for>">
</p>

# <Study Title>

<One clear sentence describing what the protocol/harness does and what it is for, naming the first dataset or testbed without reducing the project identity to a single dataset.>

<Author / Lab / ORCID>
**Correspondence:** <contact or placeholder>
**Status:** <e.g., Private draft (0.1.0-draft, protocol_only_no_measurements) | Public release (vX.Y.Z)>

---

## About this project
<Short summary of the research question, harness components, and target audience.>

## Dependencies
- **BRIK64 CLI (showcase & docs):** https://github.com/brik64/brik64 · https://docs.brik64.tech/cli
- **BRIK64 Logic Library:** https://github.com/brik64/brik64-logic
- **BRIK64 Agent Skills:** https://github.com/brik64/skills
- **BRIK64 Documentation:** https://docs.brik64.tech
- <Language runtime and domain packages>

## Table of Contents
...

## How BRIK64 is used in this study
<State honestly whether the harness already invokes the CLI or whether the mapping is intended.>
<Include the 5-phase table (Plan/freeze, Find & import logics, Run harness, Deposit artefacts, Review) with real CLI commands, skills status, logic IDs with DRAFT/NOT STARTED status, and repo artefact paths.>
<Include a short Mermaid flowchart of the 5 phases.>

## Reproduce and review
<State honestly whether measurements are present yet.>
<List where data/, logics/, logs/, and reports/ live (or will live).>
<Provide exact offline test commands runnable today.>
<Provide exact brik64 logic import / verify, brik64 check, SHA-256 verification, and re-scoring commands for deposited artefacts.>

...

<p align="center">
  <img src="assets/brik64-logo-horizontal-white.svg" alt="BRIK64" width="180">
</p>
```

---

## 3. Pre-Run Plan and Freeze Checklist

Before collecting empirical measurements:

1. **Declare open parameters explicitly (`null` / `TBD`)** in the protocol config rather than hard-coding unverified numbers.
2. **Freeze inputs and splits** (e.g., calibration vs. held-out, controls, random seed) before running candidate pipelines.
3. **Record the environment pin** in `logs/environment_pin.json` (runtime version, package versions, OS/platform, `brik64 version`, and RNG seed).
4. **Pin the `brik64-logic` revision**: `brik64-cli` may default `--ref` to an older commit than `brik64-logic` `main`. Always record either the exact `--ref <commit>` or the commit hash of the local `--source <dir>` checkout used.

---

## 4. Data and SHA-256 Manifests (`data/`)

- Keep raw cache directories out of version control (`.gitignore`).
- Commit a machine-readable `data/targets_pin.json` (or equivalent dataset pin) recording archive identifiers, access/licence terms, and retrieval dates.
- Commit `data/SHA256SUMS` for every pinned input file and frozen config so reviewers can verify inputs with:

```bash
sha256sum -c data/SHA256SUMS
```

---

## 5. Importing and Verifying Logics (`logics/`)

Only import logics that genuinely fit the study's domain. Do not force unrelated logics into a study; list missing capabilities honestly as `NOT STARTED` catalog slots.

```bash
# Discover present logics
brik64 logic list --source <path-to-brik64-logic>
brik64 logic search <query> --source <path-to-brik64-logic>
brik64 logic show <logic-id> --source <path-to-brik64-logic>

# Import and SHA-256 verify a .pcd into logics/
brik64 logic import <logic-id> --dest logics/ --source <path-to-brik64-logic>
brik64 logic verify logics/<file>.pcd --id <logic-id> --offline --source <path-to-brik64-logic> --json \
  > logs/brik64_verify.json
```

Record the imported `.pcd` filenames, logic IDs, SHA-256 digests, and `brik64-logic` commit hash in `logics/MANIFEST.sha256`.

---

## 6. Validation and Logs (`logs/` and `reports/`)

1. **Offline test suite:** Run the deterministic offline tests (e.g., `python -m pytest -q`) and ensure synthetic fault injectors and controls behave as specified.
2. **PCD validation via CLI:** Validate imported `.pcd` artefacts against a configured check-service origin or a configured local engine adapter (the CLI has no default origin and does not evaluate rules locally):

```bash
brik64 check logics/<file>.pcd --json --endpoint <configured-check-url> > logs/brik64_check.json
# or with a configured local engine adapter:
# brik64 check logics/<file>.pcd --json --engine <path-to-local-engine-adapter> > logs/brik64_check.json
```

Record exit codes faithfully (`0` PASS, `1` REJECT, `2` usage, `3` INCONCLUSIVE, `4` internal).

3. **Deterministic reports:** Write both machine-readable (`reports/<stem>.json`) and human-readable (`reports/<stem>.md`) summaries with counts `(k, n)` before rates, explicit `not run` markers for zero denominators, and embedded input SHA-256 checksums.
4. **Honesty rule:** Never invent measurements, hashes, logs, or skill files. If a phase has not been run yet, mark the repository status explicitly (for example, `protocol_only_no_measurements`).

---

## 7. Study Banner (`brand/make_banner.py`)

Each study repository reuses the existing 1500×500 artwork system (gradient, dotted arcs, and side icons) via `brand/make_banner.py` rather than inventing a new visual layout or redrawing `assets/brik64-logo-horizontal-white.svg`. Typography is rendered with Inter Tight when installed locally, with automatic fallback to DejaVu Sans / Liberation Sans. When `--logo` points to an SVG file (the default official horizontal white+blue alpha mark), `rsvg-convert` is required on `PATH` to rasterize it without recolouring.

```bash
python brand/make_banner.py \
  --discipline ASTROPHYSICS \
  --title "SILENT ERRORS" \
  --phrase "Find the errors that look like results." \
  --output brand/banner.png
```

| Flag | Required | Description |
| --- | --- | --- |
| `--discipline` | Yes | Uppercase discipline kicker above the title (e.g., `ASTROPHYSICS`). |
| `--title` | Yes | Main banner title; in multi-word titles, the final word is highlighted in cyan. |
| `--phrase` | Yes | One-line slogan below the title. |
| `--subtitle` | No | Longer study description under the phrase (automatically wrapped to fit). |
| `--author` | No | Footer line below the logo. The default line includes the Academia host (`ub.academia.edu/CarlosPerez`) strictly as a profile URL, not as an institutional affiliation, and omits any email address. |
| `--base` | No | Existing 1500×500 base artwork to reuse (default: `brand/banner.png`). When re-rendering from an already-rendered banner, pass a clean pre-text base copy so typography is not erased twice. |
| `--logo` | No | Path to the official BRIK64 horizontal mark pasted verbatim at the bottom (default: `assets/brik64-logo-horizontal-white.svg`; requires `rsvg-convert` for `.svg`). |
| `--output` | No | Output PNG path (default: `brand/banner.png`). |
| `--logo-width` | No | Display width of the pasted logo in pixels (default: `200`). |

---

## 8. References

- BRIK64 CLI documentation: [https://docs.brik64.tech/cli](https://docs.brik64.tech/cli)
- BRIK64 Logic Library guide: [https://docs.brik64.tech/cli-v01/logic-library](https://docs.brik64.tech/cli-v01/logic-library)
- Reference implementation of this template: [`README.md`](README.md) (`silent-errors-ai-science`)
- Series of proposed open-source studies: [`STUDIES.md`](STUDIES.md)
