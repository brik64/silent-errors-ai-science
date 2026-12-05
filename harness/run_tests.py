#!/usr/bin/env python3
"""Run the repository pytest suite against a target Python tree.

Usage:
    python3 harness/run_tests.py <python-tree-dir> [pytest-args...]

Example:
    python3 harness/run_tests.py seed/python -v
    python3 harness/run_tests.py tracks/python -v
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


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
    pkg_dir = target_tree / "silent_errors_tess"
    if not pkg_dir.is_dir():
        print(
            f"Error: {target_tree} does not contain a silent_errors_tess/ package.",
            file=sys.stderr,
        )
        return 2

    pytest_args = args[1:]
    env = os.environ.copy()
    existing_pp = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = (
        f"{target_tree}{os.pathsep}{existing_pp}" if existing_pp else str(target_tree)
    )

    cmd = [
        sys.executable,
        "-m",
        "pytest",
        "-o",
        "pythonpath=",
        str(repo_root / "tests"),
        *pytest_args,
    ]
    print(f"[harness] target_tree={target_tree}")
    print(f"[harness] cmd={' '.join(cmd)}")
    return subprocess.call(cmd, cwd=str(repo_root), env=env)


if __name__ == "__main__":
    raise SystemExit(main())
