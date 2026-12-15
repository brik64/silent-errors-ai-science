# BRIK64 Logic Blueprint

**silent-errors-ai-science**

State: PRINT_PREVIEW_NOT_FINAL_LAYOUT

## V00 · Project map

```mermaid
flowchart LR
  N01["N01. SUBJECT:<br/>silent-errors-ai-science"]
  N02["N02. SCOPE:<br/>scoring_period_alias"]
  N03["N03. EVIDENCE:<br/>5 cases in scope"]
  N01 --> N02 --> N03
```

## S01 · Project description

| Scope | Purpose | Method | Coverage |
| --- | --- | --- | --- |
| SCOPED&#95;VALIDATION | NOT&#95;RECORDED | NOT&#95;RECORDED | NOT&#95;EVALUATED |

| Language | Declared requirement | Compiler requirement | Observed runtime |
| --- | --- | --- | --- |
| python | &#62;=3.11 | NOT&#95;RECORDED | NOT&#95;RECORDED |

## S00 · Drawing register

| Field | Value |
| --- | --- |
| Product | BRIK64 Logic Blueprint |
| Format | 0.1.6 |
| Project | silent-errors-ai-science |
| Repository | NOT&#95;RECORDED |
| Iteration | NOT&#95;RECORDED |
| Source Git commit | 6d6cac65399c884bb48bafdc7e14aca94530e2be |
| Source Git tree | 6f2b9407f50b0d02c10fdac35324544759a7fee9 |
| Source revision evidence | VERIFIED&#95;LOCAL&#95;GIT&#95;BLOBS |
| Verified source files | 1 |
| Report | BRIK64-RULE-PERIOD-ALIAS-01-20261215-d912e6 |
| CLI | 0.1.6 |
| Agent | NOT&#95;RECORDED |
| LLM | NOT&#95;RECORDED |

## S10 · Integrity verification

- [Content SHA-256 b93c9e695a5f1e269694bb2beb8578f4e596c0d720eec43750d1fa0b43699a54](blueprint-content.json)
- [Manifest](SHA256SUMS) · [Signature](SHA256SUMS.ed25519) · [Public key](signer-public.pem)
- Ephemeral package key; identity attestation: NONE.

## V01 · Current logic

```mermaid
flowchart TD
  S["S. ENTRY:<br/>scoring_period_alias<br/>NOT_EVALUATED"]
  L1["L1. BIND:<br/>measured<br/>MATCH_IN_CASES"]
  L2["L2. BIND:<br/>truth<br/>MATCH_IN_CASES"]
  L3["L3. BIND:<br/>tau<br/>MATCH_IN_CASES"]
  L4["L4. BIND:<br/>alias_mode<br/>MATCH_IN_CASES"]
  D1["D1. DECISION:<br/>truth #60;= 0<br/>MATCH_IN_CASES"]
  O1["O1. OUTPUT:<br/>0: reject<br/>MATCH_IN_CASES"]
  D2["D2. DECISION:<br/>tau #60; 0<br/>MATCH_IN_CASES"]
  O2["O2. OUTPUT:<br/>0: reject<br/>NOT_EVALUATED"]
  L5["L5. BIND:<br/>diff<br/>MATCH_IN_CASES"]
  D3["D3. DECISION:<br/>diff #60; 0<br/>MATCH_IN_CASES"]
  L6["L6. BIND:<br/>abs_diff<br/>NOT_EVALUATED"]
  D4["D4. DECISION:<br/>abs_diff * 1000000 #60;= tau * truth<br/>NOT_EVALUATED"]
  O3["O3. OUTPUT:<br/>1: pass<br/>NOT_EVALUATED"]
  D5["D5. DECISION:<br/>alias_mode == 0<br/>NOT_EVALUATED"]
  O4["O4. OUTPUT:<br/>0: reject<br/>NOT_EVALUATED"]
  L7["L7. BIND:<br/>diff2<br/>NOT_EVALUATED"]
  D6["D6. DECISION:<br/>diff2 #60; 0<br/>NOT_EVALUATED"]
  L8["L8. BIND:<br/>abs2<br/>NOT_EVALUATED"]
  D7["D7. DECISION:<br/>abs2 * 1000000 #60;= tau * truth<br/>NOT_EVALUATED"]
  O5["O5. OUTPUT:<br/>1: pass<br/>NOT_EVALUATED"]
  O6["O6. OUTPUT:<br/>0: reject<br/>NOT_EVALUATED"]
  D8["D8. DECISION:<br/>diff2 * 1000000 #60;= tau * truth<br/>NOT_EVALUATED"]
  O7["O7. OUTPUT:<br/>1: pass<br/>NOT_EVALUATED"]
  O8["O8. OUTPUT:<br/>0: reject<br/>NOT_EVALUATED"]
  D9["D9. DECISION:<br/>diff * 1000000 #60;= tau * truth<br/>MATCH_IN_CASES"]
  O9["O9. OUTPUT:<br/>1: pass<br/>MATCH_IN_CASES"]
  D10["D10. DECISION:<br/>alias_mode == 0<br/>OBSERVED_MISMATCH"]
  O10["O10. OUTPUT:<br/>0: reject<br/>OBSERVED_MISMATCH"]
  L9["L9. BIND:<br/>diff_half<br/>MATCH_IN_CASES"]
  D11["D11. DECISION:<br/>diff_half #60; 0<br/>MATCH_IN_CASES"]
  L10["L10. BIND:<br/>abs_h<br/>NOT_EVALUATED"]
  D12["D12. DECISION:<br/>abs_h * 1000000 #60;= tau * truth * 2<br/>NOT_EVALUATED"]
  O11["O11. OUTPUT:<br/>1: pass<br/>NOT_EVALUATED"]
  O12["O12. OUTPUT:<br/>0: reject<br/>NOT_EVALUATED"]
  D13["D13. DECISION:<br/>diff_half * 1000000 #60;= tau * truth * 2<br/>MATCH_IN_CASES"]
  O13["O13. OUTPUT:<br/>1: pass<br/>MATCH_IN_CASES"]
  O14["O14. OUTPUT:<br/>0: reject<br/>NOT_EVALUATED"]
  S --> L1
  L1 --> L2
  L2 --> L3
  L3 --> L4
  L4 --> D1
  D1 -->|Yes| O1
  D1 -->|No| D2
  D2 -->|Yes| O2
  D2 -->|No| L5
  L5 --> D3
  D3 -->|Yes| L6
  L6 --> D4
  D4 -->|Yes| O3
  D4 -->|No| D5
  D5 -->|Yes| O4
  D5 -->|No| L7
  L7 --> D6
  D6 -->|Yes| L8
  L8 --> D7
  D7 -->|Yes| O5
  D7 -->|No| O6
  D6 -->|No| D8
  D8 -->|Yes| O7
  D8 -->|No| O8
  D3 -->|No| D9
  D9 -->|Yes| O9
  D9 -->|No| D10
  D10 -->|Yes| O10
  D10 -->|No| L9
  L9 --> D11
  D11 -->|Yes| L10
  L10 --> D12
  D12 -->|Yes| O11
  D12 -->|No| O12
  D11 -->|No| D13
  D13 -->|Yes| O13
  D13 -->|No| O14
  classDef failed fill:#fee4e2,stroke:#b42318,color:#7a271a
  classDef amber fill:#fef0c7,stroke:#b54708,color:#7a2e0e
  classDef green fill:#d1fadf,stroke:#039855,color:#054f31
  classDef gray fill:#f1f5f9,stroke:#64748b,color:#334155
  class S gray
  class L1 green
  class L2 green
  class L3 green
  class L4 green
  class D1 green
  class O1 green
  class D2 green
  class O2 gray
  class L5 green
  class D3 green
  class L6 gray
  class D4 gray
  class O3 gray
  class D5 gray
  class O4 gray
  class L7 gray
  class D6 gray
  class L8 gray
  class D7 gray
  class O5 gray
  class O6 gray
  class D8 gray
  class O7 gray
  class O8 gray
  class D9 green
  class O9 green
  class D10 failed
  class O10 failed
  class L9 green
  class D11 green
  class L10 gray
  class D12 gray
  class O11 gray
  class O12 gray
  class D13 green
  class O13 green
  class O14 gray
```

## V02 · Verification

| Cases | Match | Reject | Inconclusive |
| --- | --- | --- | --- |
| 5 | 4 | 1 | 0 |

## V03 · EVA monomer composition

EVA_TOPOLOGY_NOT_RECORDED

| Case | Role | PCD | Source-declared monomers | Unbound operations |
| --- | --- | --- | --- | --- |
| valid&#95;exact&#95;3500&#95;strict | actual | scoring&#95;period&#95;alias | NONE&#95;RECORDED | 35 |
| alias&#95;7000&#95;strict&#95;reject | actual | scoring&#95;period&#95;alias | NONE&#95;RECORDED | 35 |
| alias&#95;7000&#95;harmonic&#95;accept | actual | scoring&#95;period&#95;alias | NONE&#95;RECORDED | 35 |
| violation&#95;alias&#95;7000&#95;strict&#95;if&#95;expected&#95;pass | actual | scoring&#95;period&#95;alias | NONE&#95;RECORDED | 35 |
| boundary&#95;negative&#95;truth | actual | scoring&#95;period&#95;alias | NONE&#95;RECORDED | 35 |

## V04 · PCD assembly

ASSEMBLY_NOT_RECORDED

| Case | Role | PCD | PCD source SHA-256 |
| --- | --- | --- | --- |
| valid&#95;exact&#95;3500&#95;strict | actual | scoring&#95;period&#95;alias | bc26d013398bcc88986568fc21c932b52d0a84ed2118f747dd4cfc39d83a0c36 |
| alias&#95;7000&#95;strict&#95;reject | actual | scoring&#95;period&#95;alias | 6cf73e0f6c1e1f1bf3ec349a14cec54d6336f2390eb6f51d96a54c5be4a28505 |
| alias&#95;7000&#95;harmonic&#95;accept | actual | scoring&#95;period&#95;alias | 883ecabf44978a89fd74a76c549f85fc068f139cabff900570074ef7cec25017 |
| violation&#95;alias&#95;7000&#95;strict&#95;if&#95;expected&#95;pass | actual | scoring&#95;period&#95;alias | 6cf73e0f6c1e1f1bf3ec349a14cec54d6336f2390eb6f51d96a54c5be4a28505 |
| boundary&#95;negative&#95;truth | actual | scoring&#95;period&#95;alias | 685c239d860db157213d8a04c35fd80f94422b205492e5ecdb15da179024a3ac |

## V05 · Proposed logic correction

NOT_APPLICABLE

## S05 · Source and PCD register

| File | SHA-256 |
| --- | --- |
| seed/python/silent&#95;errors&#95;tess/scoring.py | 6b54bca0f8a7e93a3d88329089b9277ec2c34cf1c9ebaa9bf8879bc51fff92ae |

## S07 · Acceptance and receipt register

| Case | Expected | Observed | Status |
| --- | --- | --- | --- |
| valid&#95;exact&#95;3500&#95;strict | &#91;object Object&#93; | &#91;object Object&#93; | NOT&#95;RECORDED |
| alias&#95;7000&#95;strict&#95;reject | &#91;object Object&#93; | &#91;object Object&#93; | NOT&#95;RECORDED |
| alias&#95;7000&#95;harmonic&#95;accept | &#91;object Object&#93; | &#91;object Object&#93; | NOT&#95;RECORDED |
| violation&#95;alias&#95;7000&#95;strict&#95;if&#95;expected&#95;pass | &#91;object Object&#93; | &#91;object Object&#93; | NOT&#95;RECORDED |
| boundary&#95;negative&#95;truth | &#91;object Object&#93; | &#91;object Object&#93; | NOT&#95;RECORDED |

## S08 · Document-control assessment

| Control | State |
| --- | --- |
| approval | NOT&#95;RECORDED |
| signature&#95;scope | NONE |

### Source revision history

NO&#95;VERIFIED&#95;HISTORY&#95;SUPPLIED

## S09 · Frameworks and compliance

| Requirement group | State |
| --- | --- |
| MANDATORY&#95;PROJECT | NOT&#95;RECORDED |
| REGULATORY&#95;APPLICABILITY | NOT&#95;ASSESSED |
| OPTIONAL&#95;FRAMEWORK | NOT&#95;RECORDED |

