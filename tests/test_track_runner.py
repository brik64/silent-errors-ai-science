from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest


@pytest.mark.parametrize("target", ["seed/python", "tracks/python"])
def test_track_runner_and_its_child_import_the_requested_tree(tmp_path, target):
    harness = tmp_path / "harness"
    harness.mkdir()
    source = Path(__file__).resolve().parents[1] / "harness" / "run_tests.py"
    shutil.copyfile(source, harness / source.name)

    for location, name in [(tmp_path, "root"), (tmp_path / target, "requested")]:
        package = location / "silent_errors_tess"
        package.mkdir(parents=True)
        (package / "__init__.py").write_text(f"MARKER = {name!r}\n", encoding="utf-8")

    tests = tmp_path / "tests"
    tests.mkdir()
    (tests / "test_probe.py").write_text(
        "import subprocess, sys\n"
        "import silent_errors_tess as package\n"
        "def test_origin():\n"
        "    assert package.MARKER == 'requested'\n"
        "    actual = subprocess.check_output([sys.executable, '-c', "
        "'import silent_errors_tess as m; print(m.MARKER)'], text=True)\n"
        "    assert actual.strip() == 'requested'\n",
        encoding="utf-8",
    )
    result = subprocess.run(
        [sys.executable, str(harness / source.name), target, "-q"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert f"imported_package={tmp_path / target / 'silent_errors_tess' / '__init__.py'}" in result.stdout


def test_pcd_is_not_a_python_track():
    root = Path(__file__).resolve().parents[1]
    result = subprocess.run(
        [sys.executable, str(root / "harness" / "run_tests.py"), "tracks/pcd"],
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert result.returncode == 2
    assert "For PCD, see harness/README.md." in result.stderr
