#!/usr/bin/env python3
"""Run the shared pytest suite against the requested Python checkout."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


_BOOTSTRAP = """
import importlib.util
import sys
from pathlib import Path

expected = Path(sys.argv[1]).resolve()
spec = importlib.util.find_spec("silent_errors_tess")
if spec is None or spec.origin is None or Path(spec.origin).resolve() != expected:
    actual = None if spec is None else spec.origin
    raise SystemExit(f"Wrong Python package: expected {expected}; resolved {actual}")

import silent_errors_tess
import pytest

actual = Path(silent_errors_tess.__file__).resolve()
if actual != expected:
    raise SystemExit(f"Wrong Python package: expected {expected}; loaded {actual}")
print(f"[harness] imported_package={actual}", flush=True)
raise SystemExit(pytest.main(sys.argv[2:]))
"""


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        print(
            "Usage: python3 harness/run_tests.py <python-tree-dir> [pytest-args...]",
            file=sys.stderr,
        )
        return 2

    repo_root = Path(__file__).resolve().parent.parent
    target_tree = (repo_root / args[0]).resolve()
    init = target_tree / "silent_errors_tess" / "__init__.py"
    if not init.is_file():
        print(
            f"Error: {target_tree} does not contain a silent_errors_tess/ Python package. "
            "For PCD, see harness/README.md.",
            file=sys.stderr,
        )
        return 2

    env = os.environ.copy()
    # Do not let the repository root shadow the requested package. Subprocesses
    # spawned by the tests inherit this too.
    env["PYTHONSAFEPATH"] = "1"
    existing_pp = env.get("PYTHONPATH")
    env["PYTHONPATH"] = os.pathsep.join(
        (str(target_tree), existing_pp) if existing_pp else (str(target_tree),)
    )

    cmd = [
        sys.executable,
        "-P",
        "-c",
        _BOOTSTRAP,
        str(init),
        "-o",
        "pythonpath=",
        str(repo_root / "tests"),
        *args[1:],
    ]
    print(f"[harness] target_tree={target_tree}", flush=True)
    return subprocess.call(cmd, cwd=repo_root, env=env)


if __name__ == "__main__":
    raise SystemExit(main())
