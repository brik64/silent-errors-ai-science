# Why seven days fails the strict check

The test period is 3.5 days. A candidate of seven days is exactly twice that period. Strict mode rejects it. Harmonic mode accepts it. The negative control deliberately asks strict mode to accept it, so a working check should report a mismatch.

[Read the Blueprint](BLUEPRINT.md) · [Download PDF](BRIK64-LOGIC-BLUEPRINT.pdf) · [Inspect receipts](receipts.json) · [Check file hashes](SHA256SUMS)

The public CLI v0.1.6 run returned **4 PASS, 1 REJECT, 0 INCONCLUSIVE**. The aggregate verdict was **REJECT** and the command returned exit code 1. The rejected case was `violation_alias_7000_strict_if_expected_pass`.

The run covers five declared PCD cases. Python-to-PCD equivalence and end-to-end FITS processing remain outside its scope. The SHA-256 of `seed/python/silent_errors_tess/scoring.py` remained `6b54bca0f8a7e93a3d88329089b9277ec2c34cf1c9ebaa9bf8879bc51fff92ae`.

## Reproduce the check

Use the [v0.1.6 CLI](https://github.com/brik64/brik64/releases/tag/v0.1.6) with Node.js 24 or newer. From a clean checkout of [the audited revision](https://github.com/brik64/silent-errors-ai-science/tree/6d6cac65399c884bb48bafdc7e14aca94530e2be), run the following command with a fresh output directory. Validation sends the PCD cases to the hosted service.

```sh
brik64 validate --suite tracks/pcd/validation-suite.json --lang en --out ../period-alias-run --root . --json
```

Compare case IDs, expectations and observed values. Request IDs and timestamps vary by run. The signature files can be checked against the included public key, which alone does not establish signer identity.
