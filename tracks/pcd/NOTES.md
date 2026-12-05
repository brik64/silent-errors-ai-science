# PCD Track Improvement Notes (`/tracks/pcd/NOTES.md`)

This file records improvement ideas for `/tracks/pcd/`. None of these are applied to `/seed/pcd-v0.1.4/`, which remains frozen and byte-identical to the initial extraction.

## Candidate Improvements

1. **Explicit alias-mode separation**: Split `scoring_period_alias.pcd` into explicit strict and harmonic sub-circuits with distinct return codes for `exact_match`, `harmonic_alias_2x`, `harmonic_alias_half`, and `mismatch`, so callers cannot conflate a 2x harmonic alias with an exact period recovery.
2. **Explicit inconclusive code for unset tolerances**: Standardize return code `2` (`inconclusive_unset_tolerance`) across `protocol_defaults.pcd`, `scoring_period_alias.pcd`, and `scoring_tolerances_units.pcd` whenever `tau_period` or `tau_depth` is unset (`null` in JSON).
3. **Unit-scaling guard at boundary**: Enforce fractional depth bounds `(0, 1000000)` ppm before any scoring comparison so percent-scaled depth (`*100`) is rejected even when `detection_flag == 0`.
4. **Re-run hosted validation**: Once `https://check.brik64.tech` returns verdicts instead of `engine_unavailable`, re-run `brik64 validate --suite` on `/tracks/pcd/validation-suite.json` and record observed `PASS`/`REJECT` receipts.
