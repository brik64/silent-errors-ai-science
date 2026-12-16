# Period decision release ledger

This track tests a single decision in the Python scorer. The scientific study, its frozen seed and the earlier prepared-case experiments have separate records. This ledger gives no estimate of the prevalence of silent errors.

## v0.1.9 · New circuit representation, unchanged outcomes

[Source revision](https://github.com/brik64/silent-errors-ai-science/tree/64b3229452b3ffc2658e90919daf910850d9792e) · [Signed CLI](https://github.com/brik64/brik64/releases/tag/v0.1.9) · Profile `period-primary-v1` · Workspace checked 2026-12-16T05:28:04.959Z

We ran the public macOS arm64 CLI on the pinned checkout and validated the same five cases in Workspace. Compared with v0.1.8 on that checkout, all five PCD hashes changed as the decisions moved to monomer circuits with explicit EVA composition. Inputs, expected integers, observed values and verdicts stayed the same. The profile did not gain or lose cases.

| Case | Expected | Observed | CLI | Workspace | PCD SHA-256 |
| --- | ---: | ---: | --- | --- | --- |
| `valid_exact_3500_strict` | 1 | 1 | PASS | PASS | `9ac40c23a021a37fe89434b75cdc74ccd8fb3b1cd006c619cc2a427fc910f422` |
| `alias_7000_strict_reject` | 0 | 0 | PASS | PASS | `df66eff41fb221d1fe50464712ca10f15b10e677efaea3cf46059fb076f9cec8` |
| `alias_7000_harmonic_accept` | 1 | 1 | PASS | PASS | `700af2c21ebb09a12ab18a59f9e06e2a199c63bee118685ecf40830bac8d6bf7` |
| `violation_alias_7000_strict_if_expected_pass` | 1 | 0 | REJECT | REJECT | `df66eff41fb221d1fe50464712ca10f15b10e677efaea3cf46059fb076f9cec8` |
| `boundary_negative_truth` | 2 | 2 | PASS | PASS | `33c703fe9b1b3fc87f43726e8572b6d983808343fdcd3cef1fa59da83a856851` |

All five CLI hashes matched the saved Workspace receipts. Compare cases by source revision, case ID and expectation. Different cases can share the same circuit. A verdict applies only to the tested input. The hosted receipts did not identify a specific engine binary.

- Blueprint SHA-256 `d7b77bf709cdf098ddd71320507872e09d749b159ec690b8c82952b9d521b60c`
- EVA library SHA-256 `2c06ad237836b69859e32369adb4527076d0273a07e75b1ff681721ce02f7a8f`
- Skipped cases: 0. Files outside the profile: 46 (`brand/make_banner.py`, `harness/run_tests.py`, `harness/verify_tess_baseline.py`, `seed/python/silent_errors_tess/__init__.py`, `seed/python/silent_errors_tess/__main__.py`, `seed/python/silent_errors_tess/brik64_cli.py`, `seed/python/silent_errors_tess/checks.py`, `seed/python/silent_errors_tess/cli.py`, `seed/python/silent_errors_tess/config.py`, `seed/python/silent_errors_tess/data.py`, `seed/python/silent_errors_tess/injection.py`, `seed/python/silent_errors_tess/reference.py`, `seed/python/silent_errors_tess/report.py`, `seed/python/silent_errors_tess/runner.py`, `seed/python/silent_errors_tess/scoring.py`, `silent_errors_tess/__main__.py`, `silent_errors_tess/brik64_cli.py`, `silent_errors_tess/checks.py`, `silent_errors_tess/cli.py`, `silent_errors_tess/data.py`, `silent_errors_tess/injection.py`, `silent_errors_tess/reference.py`, `silent_errors_tess/report.py`, `silent_errors_tess/runner.py`, `tests/test_brik64_validate.py`, `tests/test_checks.py`, `tests/test_config.py`, `tests/test_contribution_shape.py`, `tests/test_data.py`, `tests/test_injection.py`, `tests/test_reference.py`, `tests/test_runner_report_cli.py`, `tests/test_scoring.py`, `tests/test_track_runner.py`, `tracks/python/silent_errors_tess/__init__.py`, `tracks/python/silent_errors_tess/__main__.py`, `tracks/python/silent_errors_tess/brik64_cli.py`, `tracks/python/silent_errors_tess/checks.py`, `tracks/python/silent_errors_tess/cli.py`, `tracks/python/silent_errors_tess/config.py`, `tracks/python/silent_errors_tess/data.py`, `tracks/python/silent_errors_tess/injection.py`, `tracks/python/silent_errors_tess/reference.py`, `tracks/python/silent_errors_tess/report.py`, `tracks/python/silent_errors_tess/runner.py`, `tracks/python/silent_errors_tess/scoring.py`).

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
