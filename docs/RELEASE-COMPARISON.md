# Period decision release ledger

This track tests a single decision in the Python scorer. The scientific study, its frozen seed and the earlier prepared-case experiments have separate records. This ledger gives no estimate of the prevalence of silent errors.

## v0.1.8 · first automatic extraction baseline

[Source revision](https://github.com/brik64/silent-errors-ai-science/tree/bdba6bc54110fb232db4aa744e1afc2723536331) · [CLI](https://github.com/brik64/brik64/releases/tag/v0.1.8) · profile `period-primary-v1`. Independent CLI and Workspace results agreed on all five inputs. An output of 1 represents acceptance, 0 rejection and 2 an invalid period. A PASS means the observed integer matched the case expectation.

| Case | Expected | Observed | Verdict | PCD SHA-256 |
| --- | ---: | ---: | --- | --- |
| valid_exact_3500_strict | 1 | 1 | PASS | `302cb7b9341b01ad0f12f7f8af07026ab134a900fd1722b6c3cf2db646756589` |
| alias_7000_strict_reject | 0 | 0 | PASS | `5183968d461f626e37bf6e4fba07e344db2cb753dbd997db5ccd219a15fca134` |
| alias_7000_harmonic_accept | 1 | 1 | PASS | `29f3de9ae3a02cfad21f39826b3af229392ad5b1a57ec7c21527a6c0c423b3d6` |
| violation_alias_7000_strict_if_expected_pass | 1 | 0 | REJECT | `5183968d461f626e37bf6e4fba07e344db2cb753dbd997db5ccd219a15fca134` |
| boundary_negative_truth | 2 | 2 | PASS | `331e83b54af1af542985c3e04879645ad0f432ba32cc793d41c9948852f5d215` |

Two rows share the same strict alias PCD. One asks whether the rule rejects the alias, while the other deliberately expects acceptance. Retain both checks. A run with five PASS results would need investigation.

## Comparing the next release

Append a dated entry for each release, including runs where nothing changed. Pin the source revision, profile, cases, expected outcomes, CLI and engine version. Compare the same cases across CLI and Workspace and record added, skipped and missing decisions, trace changes and PCD digests. A different digest requires review. Record any counterexample and retain prior evidence. If the source or expectation changed, rerun both versions against the same snapshot before attributing an improvement.

When a native target becomes available, identify the exact PCD used as input, record the output hash and runtime, and test the emitted program against the source and held-out examples. Flag unsupported constructs and partial results explicitly. A closed answer alone cannot establish equivalence for unseen inputs.
