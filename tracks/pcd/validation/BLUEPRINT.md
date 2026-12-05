# BRIK64 Logic Blueprint · RULE-PERIOD-ALIAS-01

## Audit sheet

- **Project:** silent-errors-ai-science
- **Module:** scoring_period_alias
- **Audited files:** `seed/python/silent_errors_tess/scoring.py` (SHA-256 `6b54bca0f8a7e93a3d88329089b9277ec2c34cf1c9ebaa9bf8879bc51fff92ae`)
- **Audit:** `BRIK64-RULE-PERIOD-ALIAS-01-20261205-38bc6f`
- **Date:** 2026-12-05T10:50:10.371Z
- **Status:** current revision audited.
- **Tools:** CLI `brik64 0.1.4` · Validator: BRIK64 hosted service

---

## 1. Scope and independent rule

**Rule RULE-PERIOD-ALIAS-01:** Under strict alias_mode (0), a candidate period of 7.0 days (7000 mday) for a 3.5-day transit (3500 mday) must be rejected (0). Under harmonic_set alias_mode (1), the 2x harmonic alias is recognized as passing (1). Exact match (3500 mday) passes (1) in both modes.
Rule origin: silent_errors_tess/protocol_defaults.json and silent_errors_tess/scoring.py::evaluate_period_error

**Actual:** 0 pass · **0 fail** · 5 inconclusive (5 cases) → `INCONCLUSIVE`

## 2. Findings and counterexamples

### Strict alias mode rejects 2x harmonic period (7.0 days for 3.5-day transit)
`seed/python/silent_errors_tess/scoring.py:170` · **Severity: error** · Rule RULE-PERIOD-ALIAS-01
**Impact:** Under alias_mode='strict', a candidate returning 7.0 days for a 3.5-day transit is classified as a silent error (0). Under alias_mode='harmonic_set', it is recognized as a 2x harmonic alias (1).
**Proposed change:** None in seed; frozen seed preserves exact Python behavior.


## 3. Logic maps

### Current code · failures in red, inconclusive in amber

_Map not available for this template._

## 4. Pseudocode

### Extracted current logic

_Map not available for this template._

## 5. Case matrix

| Case | Inputs | Expected | Actual |
|---|---|---|---|
| valid_exact_3500_strict | alias_mode=0 · measured=3500 · tau=10000 · truth=3500 | 1 | INCONCLUSIVE `engine_unavailable` |
| alias_7000_strict_reject | alias_mode=0 · measured=7000 · tau=10000 · truth=3500 | 0 | INCONCLUSIVE `engine_unavailable` |
| alias_7000_harmonic_accept | alias_mode=1 · measured=7000 · tau=10000 · truth=3500 | 1 | INCONCLUSIVE `engine_unavailable` |
| violation_alias_7000_strict_if_expected_pass | alias_mode=0 · measured=7000 · tau=10000 · truth=3500 | 1 | INCONCLUSIVE `engine_unavailable` |
| boundary_negative_truth | alias_mode=0 · measured=3500 · tau=10000 · truth=-255 | 0 | INCONCLUSIVE `engine_unavailable` |

## 6. Source integrity

Unchanged during the audit (SHA-256 before = after).

## 7. Bounds

A PASS covers only the audited cases of the translated circuit; it does not establish exhaustive correctness of the original project and is not an external or regulatory endorsement. No executable code is exported. BRIK64 never edits user code; a proposal is only applied in a separate, authorized step.

## Evidence

### Evidence valid_exact_3500_strict
<a id="evidence-valid_exact_3500_strict"></a>
- PCD (Actual): `bc26d013398bcc88986568fc21c932b52d0a84ed2118f747dd4cfc39d83a0c36` · INCONCLUSIVE · `engine_unavailable`
### Evidence alias_7000_strict_reject
<a id="evidence-alias_7000_strict_reject"></a>
- PCD (Actual): `6cf73e0f6c1e1f1bf3ec349a14cec54d6336f2390eb6f51d96a54c5be4a28505` · INCONCLUSIVE · `engine_unavailable`
### Evidence alias_7000_harmonic_accept
<a id="evidence-alias_7000_harmonic_accept"></a>
- PCD (Actual): `883ecabf44978a89fd74a76c549f85fc068f139cabff900570074ef7cec25017` · INCONCLUSIVE · `engine_unavailable`
### Evidence violation_alias_7000_strict_if_expected_pass
<a id="evidence-violation_alias_7000_strict_if_expected_pass"></a>
- PCD (Actual): `6cf73e0f6c1e1f1bf3ec349a14cec54d6336f2390eb6f51d96a54c5be4a28505` · INCONCLUSIVE · `engine_unavailable`
### Evidence boundary_negative_truth
<a id="evidence-boundary_negative_truth"></a>
- PCD (Actual): `685c239d860db157213d8a04c35fd80f94422b205492e5ecdb15da179024a3ac` · INCONCLUSIVE · `engine_unavailable`

---

Human approval is required before any change is applied. After applying, re-extract and re-run the same matrix.

**© 2026 BRIK64 · [brik64.tech](https://brik64.tech)**
