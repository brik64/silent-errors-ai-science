# Track Comparison Protocol (`/COMPARISON.md`)

This document defines how `/tracks/python/` (hand-maintained Python) and `/tracks/pcd/` (PCD-maintained logic) are compared. **This file reports no results.**

## Fair-Comparison Controls

Both tracks are evaluated under identical conditions:

- **Same requirements**: Both tracks respond to the same specification and requirement changes.
- **Same base**: Both tracks start from the exact frozen seed (`/seed/python/` and `/seed/pcd-v0.1.4/`, base SHA recorded in `/seed/SEED.md`).
- **Same hidden cases**: Any held-out or hidden evaluation cases are kept outside both tracks and applied identically to both.
- **Same tolerances**: Both tracks are scored with the same frozen `tau_period`, `tau_depth`, and `alias_mode` rules.
- **Same runtime**: Both tracks are executed in the same pinned Python/OS environment through the shared `/harness/`.

## Measures

1. **Correctness vs. frozen seed**: Agreement with the frozen seed on preserved behavior and adherence to declared requirement changes.
2. **False passes**: Cases where a run exits cleanly and reports `PASS` while violating the declared requirement or ground truth (silent errors).
3. **Detecting an inconclusive case**: Whether the track explicitly surfaces unset tolerances, out-of-scope constructs, or missing rules as `INCONCLUSIVE` rather than silently coercing them to `PASS`.
4. **Review time**: Human time required to audit a pull request and verify its claims.
5. **Reconstructing a decision**: Effort required for an independent reviewer to trace why a specific input produced a specific outcome.
6. **Regressions after a requirement change**: Number of unintended behavioral regressions introduced when a requirement is updated.

## AI Assistance Recording

AI assistance is recorded per track and per pull request (provider, model, harness, role, and human reviewer) so differences in tooling or assistance are visible alongside the measures above.

## Interpretation Rules

- Hand-written Python may match or outperform PCD-derived code on any or all measures.
- No winner is declared, and no ranking is drawn from a single case or a single pull request.
- Every comparison report must separate observed measurements, assumptions, and unknowns.
