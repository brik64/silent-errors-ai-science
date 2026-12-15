# Silent Errors evidence · BRIK64 CLI v0.1.6

On 15 December 2026, the [public CLI v0.1.6](https://github.com/brik64/brik64/releases/tag/v0.1.6) checked five declared cases for the period-alias rule. **Four matched, one deliberate mismatch was rejected, and none were inconclusive.** The audited Python file retained its SHA-256 digest.

[Read the Blueprint](../docs/evidence/period-alias-cli-016/BLUEPRINT.md) · [PDF](../docs/evidence/period-alias-cli-016/BRIK64-LOGIC-BLUEPRINT.pdf) · [Case receipts](../docs/evidence/period-alias-cli-016/receipts.json) · [Reproduction steps](../docs/evidence/period-alias-cli-016/README.md)

## What the validator observed

For a 3.5-day transit, seven days is exactly twice the reference period. Strict mode rejects that candidate. Harmonic mode accepts it. The negative control deliberately asks strict mode to accept it, which makes the aggregate verdict `REJECT` and the exit code `1`.

| Case | Expected | Observed | Verdict |
| --- | ---: | ---: | --- |
| Exact match, strict mode | 1 | 1 | PASS |
| Double period, strict mode | 0 | 0 | PASS |
| Double period, harmonic mode | 1 | 1 | PASS |
| Deliberately wrong expectation, strict mode | 1 | 0 | REJECT |
| Negative reference boundary | 0 | 0 | PASS |

## Scope and provenance

The [audited revision](https://github.com/brik64/silent-errors-ai-science/tree/6d6cac65399c884bb48bafdc7e14aca94530e2be) used the [PCD track suite](../tracks/pcd/validation-suite.json). Its SHA-256 matches the [frozen seed suite](pcd-v0.1.4/validation-suite.json).

- Suite SHA-256 `e44afdcd8046eb8d0bd87f53dd62258c25c6618eac394cad1892269603ae6bc8`
- [Python source](python/silent_errors_tess/scoring.py) SHA-256 `6b54bca0f8a7e93a3d88329089b9277ec2c34cf1c9ebaa9bf8879bc51fff92ae`
- [Report checksums](../docs/evidence/period-alias-cli-016/SHA256SUMS)

These verdicts cover the five PCD cases. Python-to-PCD equivalence, floating-point behavior near tolerance boundaries and end-to-end FITS processing remain outside this check.

## Original seed extraction

The [original extraction report](EVIDENCE-v0.1.4.md) records the earlier service outage and five inconclusive results. The [seed inventory and hashes](SEED.md) remain unchanged.
