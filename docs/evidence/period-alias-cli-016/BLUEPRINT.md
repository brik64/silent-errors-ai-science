# BRIK64 Logic Blueprint · RULE-PERIOD-ALIAS-01

## Audit sheet

- **Project:** silent-errors-ai-science
- **Module:** scoring_period_alias
- **Audited files:** `seed/python/silent_errors_tess/scoring.py` (SHA-256 `6b54bca0f8a7e93a3d88329089b9277ec2c34cf1c9ebaa9bf8879bc51fff92ae`)
- **Source language:** python (1 files; detected by extension) · declared requirement `>=3.11` · observed runtime: not recorded.
- **Audit:** `BRIK64-RULE-PERIOD-ALIAS-01-20261215-d912e6`
- **Date:** 2026-12-15T19:28:57.128Z
- **Status:** current revision audited.
- Fidelity: not verified; verdicts cover the PCD only.
- **Tools:** CLI `brik64 0.1.6` · Validator: BRIK64 hosted service

---

## 1. Scope and independent rule

**Rule RULE-PERIOD-ALIAS-01:** Under strict alias_mode (0), a candidate period of 7.0 days (7000 mday) for a 3.5-day transit (3500 mday) must be rejected (0). Under harmonic_set alias_mode (1), the 2x harmonic alias is recognized as passing (1). Exact match (3500 mday) passes (1) in both modes.
Rule origin: silent_errors_tess/protocol_defaults.json and silent_errors_tess/scoring.py::evaluate_period_error

**Actual:** 4 pass · **1 fail** · 0 inconclusive (5 cases) → `REJECT`

## 2. Findings and counterexamples

### Strict alias mode rejects 2x harmonic period (7.0 days for 3.5-day transit)
`seed/python/silent_errors_tess/scoring.py:170` · **Severity: error** · Rule RULE-PERIOD-ALIAS-01
**Impact:** Under alias_mode='strict', a candidate returning 7.0 days for a 3.5-day transit is classified as a silent error (0). Under alias_mode='harmonic_set', it is recognized as a 2x harmonic alias (1).
**Proposed change:** None in seed; frozen seed preserves exact Python behavior.

- **violation_alias_7000_strict_if_expected_pass** · Inputs: alias_mode=0 · measured=7000 · tau=10000 · truth=3500 · Expected **1** · Observed **0** · [Evidence](#evidence-violation_alias_7000_strict_if_expected_pass)

## 3. Logic maps

Green = verified PASS path; red = confirmed failing outcome; amber = inconclusive; neutral = not verified. Only the tested cases are covered.

### Current logic · verified branches in green, failures in red, inconclusive in amber

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#ffffff","primaryTextColor":"#102f5e","primaryBorderColor":"#244c83","lineColor":"#244c83"}}}%%
flowchart TD
  S(["scoring_period_alias"])
  S --> L1
  L1["LET measured = measured · PASS: valid_exact_3500_strict, alias_7000_strict_reject, alias_7000_harmonic_accept, boundary_negative_truth"]
  L1 --> L2
  L2["LET truth = truth · PASS: valid_exact_3500_strict, alias_7000_strict_reject, alias_7000_harmonic_accept, boundary_negative_truth"]
  L2 --> L3
  L3["LET tau = tau · PASS: valid_exact_3500_strict, alias_7000_strict_reject, alias_7000_harmonic_accept, boundary_negative_truth"]
  L3 --> L4
  L4["LET alias_mode = alias_mode · PASS: valid_exact_3500_strict, alias_7000_strict_reject, alias_7000_harmonic_accept, boundary_negative_truth"]
  L4 --> D1
  D1{"truth ≤ 0? · seed/python/silent_errors_tess/scoring.py:144 · PASS: valid_exact_3500_strict, alias_7000_strict_reject, alias_7000_harmonic_accept, boundary_negative_truth"}
  D1 -->|Yes| O1
  O1["Result: 0 · reject · PASS: boundary_negative_truth"]
  D1 -->|No| D2
  D2{"tau #lt; 0? · PASS: valid_exact_3500_strict, alias_7000_strict_reject, alias_7000_harmonic_accept"}
  D2 -->|Yes| O2
  O2["Result: 0 · reject"]
  D2 -->|No| L5
  L5["LET diff = measured - truth · PASS: valid_exact_3500_strict, alias_7000_strict_reject, alias_7000_harmonic_accept"]
  L5 --> D3
  D3{"diff #lt; 0? · PASS: valid_exact_3500_strict, alias_7000_strict_reject, alias_7000_harmonic_accept"}
  D3 -->|Yes| L6
  L6["LET abs_diff = 0 - diff"]
  L6 --> D4
  D4{"abs_diff * 1000000 ≤ tau * truth?"}
  D4 -->|Yes| O3
  O3["Result: 1 · pass"]
  D4 -->|No| D5
  D5{"alias_mode = 0? · seed/python/silent_errors_tess/scoring.py:170"}
  D5 -->|Yes| O4
  O4["Result: 0 · reject"]
  D5 -->|No| L7
  L7["LET diff2 = measured * 2 - truth"]
  L7 --> D6
  D6{"diff2 #lt; 0?"}
  D6 -->|Yes| L8
  L8["LET abs2 = 0 - diff2"]
  L8 --> D7
  D7{"abs2 * 1000000 ≤ tau * truth?"}
  D7 -->|Yes| O5
  O5["Result: 1 · pass"]
  D7 -->|No| O6
  O6["Result: 0 · reject"]
  D6 -->|No| D8
  D8{"diff2 * 1000000 ≤ tau * truth?"}
  D8 -->|Yes| O7
  O7["Result: 1 · pass"]
  D8 -->|No| O8
  O8["Result: 0 · reject"]
  D3 -->|No| D9
  D9{"diff * 1000000 ≤ tau * truth? · PASS: valid_exact_3500_strict, alias_7000_strict_reject, alias_7000_harmonic_accept"}
  D9 -->|Yes| O9
  O9["Result: 1 · pass · PASS: valid_exact_3500_strict"]
  D9 -->|No| D10
  D10{"alias_mode = 0? · seed/python/silent_errors_tess/scoring.py:170 · FAILS: violation_alias_7000_strict_if_expected_pass · PASS: alias_7000_strict_reject, alias_7000_harmonic_accept"}
  D10 -->|Yes| O10
  O10["Result: 0 · reject · FAILS: violation_alias_7000_strict_if_expected_pass · PASS: alias_7000_strict_reject"]
  D10 -->|No| L9
  L9["LET diff_half = measured - truth * 2 · PASS: alias_7000_harmonic_accept"]
  L9 --> D11
  D11{"diff_half #lt; 0? · PASS: alias_7000_harmonic_accept"}
  D11 -->|Yes| L10
  L10["LET abs_h = 0 - diff_half"]
  L10 --> D12
  D12{"abs_h * 1000000 ≤ tau * truth * 2?"}
  D12 -->|Yes| O11
  O11["Result: 1 · pass"]
  D12 -->|No| O12
  O12["Result: 0 · reject"]
  D11 -->|No| D13
  D13{"diff_half * 1000000 ≤ tau * truth * 2? · PASS: alias_7000_harmonic_accept"}
  D13 -->|Yes| O13
  O13["Result: 1 · pass · PASS: alias_7000_harmonic_accept"]
  D13 -->|No| O14
  O14["Result: 0 · reject"]
  classDef failed fill:#fee4e2,stroke:#b42318,color:#7a271a,stroke-width:3px
  classDef amber fill:#fef0c7,stroke:#b54708,color:#7a2e0e,stroke-width:2px
  classDef green fill:#d1fadf,stroke:#039855,color:#054f31,stroke-width:2px
  class L1 green
  class L2 green
  class L3 green
  class L4 green
  class D1 green
  class O1 green
  class D2 green
  class L5 green
  class D3 green
  class D9 green
  class O9 green
  class D10 failed
  class O10 failed
  class L9 green
  class D11 green
  class D13 green
  class O13 green
```

## 4. Case matrix

| Case | Inputs | Expected | Actual |
|---|---|---|---|
| valid_exact_3500_strict | alias_mode=0 · measured=3500 · tau=10000 · truth=3500 | 1 | PASS (1) |
| alias_7000_strict_reject | alias_mode=0 · measured=7000 · tau=10000 · truth=3500 | 0 | PASS (0) |
| alias_7000_harmonic_accept | alias_mode=1 · measured=7000 · tau=10000 · truth=3500 | 1 | PASS (1) |
| violation_alias_7000_strict_if_expected_pass | alias_mode=0 · measured=7000 · tau=10000 · truth=3500 | 1 | REJECT (0) |
| boundary_negative_truth | alias_mode=0 · measured=3500 · tau=10000 · truth=-255 | 0 | PASS (0) |

### PCD logic and monomer breakdown

This is a source decomposition, not an engine lowering receipt. Monomer calls are named only when declared in the PCD. Symbolic integer operations are not catalog monomer IDs.

#### valid_exact_3500_strict · actual · scoring_period_alias

- **PCD:** [cases/actual-valid_exact_3500_strict.pcd](cases/actual-valid_exact_3500_strict.pcd) · SHA-256 `bc26d013398bcc88986568fc21c932b52d0a84ed2118f747dd4cfc39d83a0c36`
- **Logic assessment:** Conforms to the expected result for this case. Expected: 1; observed: 1.
- **Decision before output:** D9 · diff * 1000000 <= tau * truth → yes.
- **Output:** O9 · 1. A failing path does not prove which statement caused the error.
- **Monomer binding:** No canonical monomer binding attested.
- **Locally derived path (matches the observed output):** L1 → L2 → L3 → L4 → D1:no → D2:no → L5 → D3:no → D9:yes → O9

```pcd
PC scoring_period_alias {
  let measured = 3500;
  let truth = 3500;
  let tau = 10000;
  let alias_mode = 0;
  if (truth <= 0) {
    OUTPUT 0;
  } else {
    if (tau < 0) {
      OUTPUT 0;
    } else {
      let diff = measured - truth;
      if (diff < 0) {
        let abs_diff = 0 - diff;
        if (abs_diff * 1000000 <= tau * truth) {
          OUTPUT 1;
        } else {
          if (alias_mode == 0) {
            OUTPUT 0;
          } else {
            let diff2 = measured * 2 - truth;
            if (diff2 < 0) {
              let abs2 = 0 - diff2;
              if (abs2 * 1000000 <= tau * truth) {
                OUTPUT 1;
              } else {
                OUTPUT 0;
              }
            } else {
              if (diff2 * 1000000 <= tau * truth) {
                OUTPUT 1;
              } else {
                OUTPUT 0;
              }
            }
          }
        }
      } else {
        if (diff * 1000000 <= tau * truth) {
          OUTPUT 1;
        } else {
          if (alias_mode == 0) {
            OUTPUT 0;
          } else {
            let diff_half = measured - truth * 2;
            if (diff_half < 0) {
              let abs_h = 0 - diff_half;
              if (abs_h * 1000000 <= tau * truth * 2) {
                OUTPUT 1;
              } else {
                OUTPUT 0;
              }
            } else {
              if (diff_half * 1000000 <= tau * truth * 2) {
                OUTPUT 1;
              } else {
                OUTPUT 0;
              }
            }
          }
        }
      }
    }
  }
}
```

| Node | Operator / call | Symbolic operation | Declared monomer |
|---|---|---|---|
| D1 | <= | I64_COMPARE_LE | Not attested |
| D2 | < | I64_COMPARE_LT | Not attested |
| L5 | - | I64_SUB | Not attested |
| D3 | < | I64_COMPARE_LT | Not attested |
| L6 | - | I64_SUB | Not attested |
| D4 | * | I64_MUL | Not attested |
| D4 | <= | I64_COMPARE_LE | Not attested |
| D4 | * | I64_MUL | Not attested |
| D5 | == | I64_COMPARE_EQ | Not attested |
| L7 | * | I64_MUL | Not attested |
| L7 | - | I64_SUB | Not attested |
| D6 | < | I64_COMPARE_LT | Not attested |
| L8 | - | I64_SUB | Not attested |
| D7 | * | I64_MUL | Not attested |
| D7 | <= | I64_COMPARE_LE | Not attested |
| D7 | * | I64_MUL | Not attested |
| D8 | * | I64_MUL | Not attested |
| D8 | <= | I64_COMPARE_LE | Not attested |
| D8 | * | I64_MUL | Not attested |
| D9 | * | I64_MUL | Not attested |
| D9 | <= | I64_COMPARE_LE | Not attested |
| D9 | * | I64_MUL | Not attested |
| D10 | == | I64_COMPARE_EQ | Not attested |
| L9 | - | I64_SUB | Not attested |
| L9 | * | I64_MUL | Not attested |
| D11 | < | I64_COMPARE_LT | Not attested |
| L10 | - | I64_SUB | Not attested |
| D12 | * | I64_MUL | Not attested |
| D12 | <= | I64_COMPARE_LE | Not attested |
| D12 | * | I64_MUL | Not attested |
| D12 | * | I64_MUL | Not attested |
| D13 | * | I64_MUL | Not attested |
| D13 | <= | I64_COMPARE_LE | Not attested |
| D13 | * | I64_MUL | Not attested |
| D13 | * | I64_MUL | Not attested |

#### alias_7000_strict_reject · actual · scoring_period_alias

- **PCD:** [cases/actual-alias_7000_strict_reject.pcd](cases/actual-alias_7000_strict_reject.pcd) · SHA-256 `6cf73e0f6c1e1f1bf3ec349a14cec54d6336f2390eb6f51d96a54c5be4a28505`
- **Logic assessment:** Conforms to the expected result for this case. Expected: 0; observed: 0.
- **Decision before output:** D10 · alias_mode == 0 → yes (suite reference: seed/python/silent_errors_tess/scoring.py:170).
- **Output:** O10 · 0. A failing path does not prove which statement caused the error.
- **Monomer binding:** No canonical monomer binding attested.
- **Locally derived path (matches the observed output):** L1 → L2 → L3 → L4 → D1:no → D2:no → L5 → D3:no → D9:no → D10:yes → O10

```pcd
PC scoring_period_alias {
  let measured = 7000;
  let truth = 3500;
  let tau = 10000;
  let alias_mode = 0;
  if (truth <= 0) {
    OUTPUT 0;
  } else {
    if (tau < 0) {
      OUTPUT 0;
    } else {
      let diff = measured - truth;
      if (diff < 0) {
        let abs_diff = 0 - diff;
        if (abs_diff * 1000000 <= tau * truth) {
          OUTPUT 1;
        } else {
          if (alias_mode == 0) {
            OUTPUT 0;
          } else {
            let diff2 = measured * 2 - truth;
            if (diff2 < 0) {
              let abs2 = 0 - diff2;
              if (abs2 * 1000000 <= tau * truth) {
                OUTPUT 1;
              } else {
                OUTPUT 0;
              }
            } else {
              if (diff2 * 1000000 <= tau * truth) {
                OUTPUT 1;
              } else {
                OUTPUT 0;
              }
            }
          }
        }
      } else {
        if (diff * 1000000 <= tau * truth) {
          OUTPUT 1;
        } else {
          if (alias_mode == 0) {
            OUTPUT 0;
          } else {
            let diff_half = measured - truth * 2;
            if (diff_half < 0) {
              let abs_h = 0 - diff_half;
              if (abs_h * 1000000 <= tau * truth * 2) {
                OUTPUT 1;
              } else {
                OUTPUT 0;
              }
            } else {
              if (diff_half * 1000000 <= tau * truth * 2) {
                OUTPUT 1;
              } else {
                OUTPUT 0;
              }
            }
          }
        }
      }
    }
  }
}
```

| Node | Operator / call | Symbolic operation | Declared monomer |
|---|---|---|---|
| D1 | <= | I64_COMPARE_LE | Not attested |
| D2 | < | I64_COMPARE_LT | Not attested |
| L5 | - | I64_SUB | Not attested |
| D3 | < | I64_COMPARE_LT | Not attested |
| L6 | - | I64_SUB | Not attested |
| D4 | * | I64_MUL | Not attested |
| D4 | <= | I64_COMPARE_LE | Not attested |
| D4 | * | I64_MUL | Not attested |
| D5 | == | I64_COMPARE_EQ | Not attested |
| L7 | * | I64_MUL | Not attested |
| L7 | - | I64_SUB | Not attested |
| D6 | < | I64_COMPARE_LT | Not attested |
| L8 | - | I64_SUB | Not attested |
| D7 | * | I64_MUL | Not attested |
| D7 | <= | I64_COMPARE_LE | Not attested |
| D7 | * | I64_MUL | Not attested |
| D8 | * | I64_MUL | Not attested |
| D8 | <= | I64_COMPARE_LE | Not attested |
| D8 | * | I64_MUL | Not attested |
| D9 | * | I64_MUL | Not attested |
| D9 | <= | I64_COMPARE_LE | Not attested |
| D9 | * | I64_MUL | Not attested |
| D10 | == | I64_COMPARE_EQ | Not attested |
| L9 | - | I64_SUB | Not attested |
| L9 | * | I64_MUL | Not attested |
| D11 | < | I64_COMPARE_LT | Not attested |
| L10 | - | I64_SUB | Not attested |
| D12 | * | I64_MUL | Not attested |
| D12 | <= | I64_COMPARE_LE | Not attested |
| D12 | * | I64_MUL | Not attested |
| D12 | * | I64_MUL | Not attested |
| D13 | * | I64_MUL | Not attested |
| D13 | <= | I64_COMPARE_LE | Not attested |
| D13 | * | I64_MUL | Not attested |
| D13 | * | I64_MUL | Not attested |

#### alias_7000_harmonic_accept · actual · scoring_period_alias

- **PCD:** [cases/actual-alias_7000_harmonic_accept.pcd](cases/actual-alias_7000_harmonic_accept.pcd) · SHA-256 `883ecabf44978a89fd74a76c549f85fc068f139cabff900570074ef7cec25017`
- **Logic assessment:** Conforms to the expected result for this case. Expected: 1; observed: 1.
- **Decision before output:** D13 · diff_half * 1000000 <= tau * truth * 2 → yes.
- **Output:** O13 · 1. A failing path does not prove which statement caused the error.
- **Monomer binding:** No canonical monomer binding attested.
- **Locally derived path (matches the observed output):** L1 → L2 → L3 → L4 → D1:no → D2:no → L5 → D3:no → D9:no → D10:no → L9 → D11:no → D13:yes → O13

```pcd
PC scoring_period_alias {
  let measured = 7000;
  let truth = 3500;
  let tau = 10000;
  let alias_mode = 1;
  if (truth <= 0) {
    OUTPUT 0;
  } else {
    if (tau < 0) {
      OUTPUT 0;
    } else {
      let diff = measured - truth;
      if (diff < 0) {
        let abs_diff = 0 - diff;
        if (abs_diff * 1000000 <= tau * truth) {
          OUTPUT 1;
        } else {
          if (alias_mode == 0) {
            OUTPUT 0;
          } else {
            let diff2 = measured * 2 - truth;
            if (diff2 < 0) {
              let abs2 = 0 - diff2;
              if (abs2 * 1000000 <= tau * truth) {
                OUTPUT 1;
              } else {
                OUTPUT 0;
              }
            } else {
              if (diff2 * 1000000 <= tau * truth) {
                OUTPUT 1;
              } else {
                OUTPUT 0;
              }
            }
          }
        }
      } else {
        if (diff * 1000000 <= tau * truth) {
          OUTPUT 1;
        } else {
          if (alias_mode == 0) {
            OUTPUT 0;
          } else {
            let diff_half = measured - truth * 2;
            if (diff_half < 0) {
              let abs_h = 0 - diff_half;
              if (abs_h * 1000000 <= tau * truth * 2) {
                OUTPUT 1;
              } else {
                OUTPUT 0;
              }
            } else {
              if (diff_half * 1000000 <= tau * truth * 2) {
                OUTPUT 1;
              } else {
                OUTPUT 0;
              }
            }
          }
        }
      }
    }
  }
}
```

| Node | Operator / call | Symbolic operation | Declared monomer |
|---|---|---|---|
| D1 | <= | I64_COMPARE_LE | Not attested |
| D2 | < | I64_COMPARE_LT | Not attested |
| L5 | - | I64_SUB | Not attested |
| D3 | < | I64_COMPARE_LT | Not attested |
| L6 | - | I64_SUB | Not attested |
| D4 | * | I64_MUL | Not attested |
| D4 | <= | I64_COMPARE_LE | Not attested |
| D4 | * | I64_MUL | Not attested |
| D5 | == | I64_COMPARE_EQ | Not attested |
| L7 | * | I64_MUL | Not attested |
| L7 | - | I64_SUB | Not attested |
| D6 | < | I64_COMPARE_LT | Not attested |
| L8 | - | I64_SUB | Not attested |
| D7 | * | I64_MUL | Not attested |
| D7 | <= | I64_COMPARE_LE | Not attested |
| D7 | * | I64_MUL | Not attested |
| D8 | * | I64_MUL | Not attested |
| D8 | <= | I64_COMPARE_LE | Not attested |
| D8 | * | I64_MUL | Not attested |
| D9 | * | I64_MUL | Not attested |
| D9 | <= | I64_COMPARE_LE | Not attested |
| D9 | * | I64_MUL | Not attested |
| D10 | == | I64_COMPARE_EQ | Not attested |
| L9 | - | I64_SUB | Not attested |
| L9 | * | I64_MUL | Not attested |
| D11 | < | I64_COMPARE_LT | Not attested |
| L10 | - | I64_SUB | Not attested |
| D12 | * | I64_MUL | Not attested |
| D12 | <= | I64_COMPARE_LE | Not attested |
| D12 | * | I64_MUL | Not attested |
| D12 | * | I64_MUL | Not attested |
| D13 | * | I64_MUL | Not attested |
| D13 | <= | I64_COMPARE_LE | Not attested |
| D13 | * | I64_MUL | Not attested |
| D13 | * | I64_MUL | Not attested |

#### violation_alias_7000_strict_if_expected_pass · actual · scoring_period_alias

- **PCD:** [cases/actual-violation_alias_7000_strict_if_expected_pass.pcd](cases/actual-violation_alias_7000_strict_if_expected_pass.pcd) · SHA-256 `6cf73e0f6c1e1f1bf3ec349a14cec54d6336f2390eb6f51d96a54c5be4a28505`
- **Logic assessment:** Contradicts the declared expectation for this case. Expected: 1; observed: 0.
- **Decision before output:** D10 · alias_mode == 0 → yes (suite reference: seed/python/silent_errors_tess/scoring.py:170).
- **Output:** O10 · 0. A failing path does not prove which statement caused the error.
- **Monomer binding:** No canonical monomer binding attested.
- **Locally derived path (matches the observed output):** L1 → L2 → L3 → L4 → D1:no → D2:no → L5 → D3:no → D9:no → D10:yes → O10

```pcd
PC scoring_period_alias {
  let measured = 7000;
  let truth = 3500;
  let tau = 10000;
  let alias_mode = 0;
  if (truth <= 0) {
    OUTPUT 0;
  } else {
    if (tau < 0) {
      OUTPUT 0;
    } else {
      let diff = measured - truth;
      if (diff < 0) {
        let abs_diff = 0 - diff;
        if (abs_diff * 1000000 <= tau * truth) {
          OUTPUT 1;
        } else {
          if (alias_mode == 0) {
            OUTPUT 0;
          } else {
            let diff2 = measured * 2 - truth;
            if (diff2 < 0) {
              let abs2 = 0 - diff2;
              if (abs2 * 1000000 <= tau * truth) {
                OUTPUT 1;
              } else {
                OUTPUT 0;
              }
            } else {
              if (diff2 * 1000000 <= tau * truth) {
                OUTPUT 1;
              } else {
                OUTPUT 0;
              }
            }
          }
        }
      } else {
        if (diff * 1000000 <= tau * truth) {
          OUTPUT 1;
        } else {
          if (alias_mode == 0) {
            OUTPUT 0;
          } else {
            let diff_half = measured - truth * 2;
            if (diff_half < 0) {
              let abs_h = 0 - diff_half;
              if (abs_h * 1000000 <= tau * truth * 2) {
                OUTPUT 1;
              } else {
                OUTPUT 0;
              }
            } else {
              if (diff_half * 1000000 <= tau * truth * 2) {
                OUTPUT 1;
              } else {
                OUTPUT 0;
              }
            }
          }
        }
      }
    }
  }
}
```

| Node | Operator / call | Symbolic operation | Declared monomer |
|---|---|---|---|
| D1 | <= | I64_COMPARE_LE | Not attested |
| D2 | < | I64_COMPARE_LT | Not attested |
| L5 | - | I64_SUB | Not attested |
| D3 | < | I64_COMPARE_LT | Not attested |
| L6 | - | I64_SUB | Not attested |
| D4 | * | I64_MUL | Not attested |
| D4 | <= | I64_COMPARE_LE | Not attested |
| D4 | * | I64_MUL | Not attested |
| D5 | == | I64_COMPARE_EQ | Not attested |
| L7 | * | I64_MUL | Not attested |
| L7 | - | I64_SUB | Not attested |
| D6 | < | I64_COMPARE_LT | Not attested |
| L8 | - | I64_SUB | Not attested |
| D7 | * | I64_MUL | Not attested |
| D7 | <= | I64_COMPARE_LE | Not attested |
| D7 | * | I64_MUL | Not attested |
| D8 | * | I64_MUL | Not attested |
| D8 | <= | I64_COMPARE_LE | Not attested |
| D8 | * | I64_MUL | Not attested |
| D9 | * | I64_MUL | Not attested |
| D9 | <= | I64_COMPARE_LE | Not attested |
| D9 | * | I64_MUL | Not attested |
| D10 | == | I64_COMPARE_EQ | Not attested |
| L9 | - | I64_SUB | Not attested |
| L9 | * | I64_MUL | Not attested |
| D11 | < | I64_COMPARE_LT | Not attested |
| L10 | - | I64_SUB | Not attested |
| D12 | * | I64_MUL | Not attested |
| D12 | <= | I64_COMPARE_LE | Not attested |
| D12 | * | I64_MUL | Not attested |
| D12 | * | I64_MUL | Not attested |
| D13 | * | I64_MUL | Not attested |
| D13 | <= | I64_COMPARE_LE | Not attested |
| D13 | * | I64_MUL | Not attested |
| D13 | * | I64_MUL | Not attested |

#### boundary_negative_truth · actual · scoring_period_alias

- **PCD:** [cases/actual-boundary_negative_truth.pcd](cases/actual-boundary_negative_truth.pcd) · SHA-256 `685c239d860db157213d8a04c35fd80f94422b205492e5ecdb15da179024a3ac`
- **Logic assessment:** Conforms to the expected result for this case. Expected: 0; observed: 0.
- **Decision before output:** D1 · truth <= 0 → yes (suite reference: seed/python/silent_errors_tess/scoring.py:144).
- **Output:** O1 · 0. A failing path does not prove which statement caused the error.
- **Monomer binding:** No canonical monomer binding attested.
- **Locally derived path (matches the observed output):** L1 → L2 → L3 → L4 → D1:yes → O1

```pcd
PC scoring_period_alias {
  let measured = 3500;
  let truth = -255;
  let tau = 10000;
  let alias_mode = 0;
  if (truth <= 0) {
    OUTPUT 0;
  } else {
    if (tau < 0) {
      OUTPUT 0;
    } else {
      let diff = measured - truth;
      if (diff < 0) {
        let abs_diff = 0 - diff;
        if (abs_diff * 1000000 <= tau * truth) {
          OUTPUT 1;
        } else {
          if (alias_mode == 0) {
            OUTPUT 0;
          } else {
            let diff2 = measured * 2 - truth;
            if (diff2 < 0) {
              let abs2 = 0 - diff2;
              if (abs2 * 1000000 <= tau * truth) {
                OUTPUT 1;
              } else {
                OUTPUT 0;
              }
            } else {
              if (diff2 * 1000000 <= tau * truth) {
                OUTPUT 1;
              } else {
                OUTPUT 0;
              }
            }
          }
        }
      } else {
        if (diff * 1000000 <= tau * truth) {
          OUTPUT 1;
        } else {
          if (alias_mode == 0) {
            OUTPUT 0;
          } else {
            let diff_half = measured - truth * 2;
            if (diff_half < 0) {
              let abs_h = 0 - diff_half;
              if (abs_h * 1000000 <= tau * truth * 2) {
                OUTPUT 1;
              } else {
                OUTPUT 0;
              }
            } else {
              if (diff_half * 1000000 <= tau * truth * 2) {
                OUTPUT 1;
              } else {
                OUTPUT 0;
              }
            }
          }
        }
      }
    }
  }
}
```

| Node | Operator / call | Symbolic operation | Declared monomer |
|---|---|---|---|
| D1 | <= | I64_COMPARE_LE | Not attested |
| D2 | < | I64_COMPARE_LT | Not attested |
| L5 | - | I64_SUB | Not attested |
| D3 | < | I64_COMPARE_LT | Not attested |
| L6 | - | I64_SUB | Not attested |
| D4 | * | I64_MUL | Not attested |
| D4 | <= | I64_COMPARE_LE | Not attested |
| D4 | * | I64_MUL | Not attested |
| D5 | == | I64_COMPARE_EQ | Not attested |
| L7 | * | I64_MUL | Not attested |
| L7 | - | I64_SUB | Not attested |
| D6 | < | I64_COMPARE_LT | Not attested |
| L8 | - | I64_SUB | Not attested |
| D7 | * | I64_MUL | Not attested |
| D7 | <= | I64_COMPARE_LE | Not attested |
| D7 | * | I64_MUL | Not attested |
| D8 | * | I64_MUL | Not attested |
| D8 | <= | I64_COMPARE_LE | Not attested |
| D8 | * | I64_MUL | Not attested |
| D9 | * | I64_MUL | Not attested |
| D9 | <= | I64_COMPARE_LE | Not attested |
| D9 | * | I64_MUL | Not attested |
| D10 | == | I64_COMPARE_EQ | Not attested |
| L9 | - | I64_SUB | Not attested |
| L9 | * | I64_MUL | Not attested |
| D11 | < | I64_COMPARE_LT | Not attested |
| L10 | - | I64_SUB | Not attested |
| D12 | * | I64_MUL | Not attested |
| D12 | <= | I64_COMPARE_LE | Not attested |
| D12 | * | I64_MUL | Not attested |
| D12 | * | I64_MUL | Not attested |
| D13 | * | I64_MUL | Not attested |
| D13 | <= | I64_COMPARE_LE | Not attested |
| D13 | * | I64_MUL | Not attested |
| D13 | * | I64_MUL | Not attested |

## 5. Source integrity

Unchanged during the audit (SHA-256 before = after).

## 6. Bounds

A PASS covers only the audited cases of the translated circuit; it does not establish exhaustive correctness of the original project and is not an external or regulatory endorsement. No executable code is exported. BRIK64 never edits user code; a proposal is only applied in a separate, authorized step.

## Evidence

### Evidence valid_exact_3500_strict
<a id="evidence-valid_exact_3500_strict"></a>
- PCD (Actual): `bc26d013398bcc88986568fc21c932b52d0a84ed2118f747dd4cfc39d83a0c36` · PASS · `expected_result_matches` · request `5ad2d249-b0db-4a8d-a230-e69074d94da9`
### Evidence alias_7000_strict_reject
<a id="evidence-alias_7000_strict_reject"></a>
- PCD (Actual): `6cf73e0f6c1e1f1bf3ec349a14cec54d6336f2390eb6f51d96a54c5be4a28505` · PASS · `expected_result_matches` · request `eb39511e-53b5-4e94-9fb6-fe84fd9721fa`
### Evidence alias_7000_harmonic_accept
<a id="evidence-alias_7000_harmonic_accept"></a>
- PCD (Actual): `883ecabf44978a89fd74a76c549f85fc068f139cabff900570074ef7cec25017` · PASS · `expected_result_matches` · request `a6a8d2a4-ebeb-462f-8802-375ff763c6ea`
### Evidence violation_alias_7000_strict_if_expected_pass
<a id="evidence-violation_alias_7000_strict_if_expected_pass"></a>
- PCD (Actual): `6cf73e0f6c1e1f1bf3ec349a14cec54d6336f2390eb6f51d96a54c5be4a28505` · REJECT · `expected_result_differs` · request `018b1af5-8af4-4b0e-99dd-b5e884f46f7a`
### Evidence boundary_negative_truth
<a id="evidence-boundary_negative_truth"></a>
- PCD (Actual): `685c239d860db157213d8a04c35fd80f94422b205492e5ecdb15da179024a3ac` · PASS · `expected_result_matches` · request `65e182ef-2246-4f96-b26e-aa33217f9325`

---

Human approval is required before any change is applied. After applying, re-extract and re-run the same matrix.

**© 2026 BRIK64 · [brik64.tech](https://brik64.tech)**

## Integrity

- **Content SHA-256:** [b93c9e695a5f1e269694bb2beb8578f4e596c0d720eec43750d1fa0b43699a54](blueprint-content.json)
- **Content signature:** [Detached Ed25519](blueprint-content.ed25519)
- **File SHA-256:** [Signed manifest](SHA256SUMS)
- **Ed25519:** [Detached signature](SHA256SUMS.ed25519) · [Public key](signer-public.pem)
- Key scope: one export. This signature verifies package integrity, not the identity of a person or organization.
