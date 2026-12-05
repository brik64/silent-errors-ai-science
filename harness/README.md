# Shared Harness (`/harness/`)

This directory provides the read-only adapter for running the repository test suite (`tests/`) against any Python tree (such as `/seed/python` or `/tracks/python`) without modifying the tests, protocol defaults, evaluator, or synthetic generator.

Neither `/tracks/python` nor `/tracks/pcd` pull requests may edit `/harness/` or `tests/`.

## Usage

```bash
python3 harness/run_tests.py seed/python
python3 harness/run_tests.py tracks/python
```

Any extra arguments after the tree path are forwarded directly to `pytest`:

```bash
python3 harness/run_tests.py seed/python -v
```
