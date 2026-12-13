# Shared validation harness

The Python and PCD tracks have different validation commands. Run these from the repository root with Python 3.11 or later. After installing the Python package and test dependencies, use:

```bash
python3 -m pip install -e . pytest
python3 -m pytest -q
python3 harness/run_tests.py seed/python -q
python3 harness/run_tests.py tracks/python -q
```

The first test command checks the root package. The harness commands check the requested Python tree and print `imported_package=` before testing. A mismatched import stops the run, rather than passing the root suite under a track label. Extra arguments are passed to pytest.

For the bounded **PCD** cases, install the signed [BRIK64 CLI v0.1.5](https://github.com/brik64/brik64/releases/tag/v0.1.5) and use the hosted validation workflow:

```bash
out="$(mktemp -d)"
brik64 validate --suite tracks/pcd/validation-suite.json --root . --lang en --out "$out/pcd" --json
```

Keep the observed per-case verdicts and artifact hashes with the PR. A mismatch or a missing hosted verdict is not a pass. The [historical receipts](../tracks/pcd/validation/BLUEPRINT.md) were inconclusive, not production coverage. This suite does not ingest FITS, run the full Python program or establish a matched-track scientific result. See the [TESS live guide](../docs/TESS-LIVE-AUDIT.md).

Neither contribution track may edit the frozen seed or shared harness/tests. Changes to shared validation infrastructure need a separate maintainer PR and do not count as a track improvement.
