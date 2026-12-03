"""Self-contained shim tests for ``silent_errors_tess validate-logics``."""

from __future__ import annotations

import hashlib
import io
import json
import os
import stat
import sys
from pathlib import Path

from silent_errors_tess.brik64_cli import (
    DEFAULT_LOGIC_IDS,
    DEFAULT_LOGIC_REF,
    EXIT_CLI_MISSING,
    EXIT_OK,
    EXIT_VALIDATION_FAILED,
    run_validate_logics,
)
from silent_errors_tess.cli import main as cli_main


def _write_brik64_shim(
    bin_dir: Path,
    *,
    engine_fingerprint: str | None = None,
    import_exit: int = 0,
    verify_exit: int = 0,
    verify_flag: bool = True,
    check_exit: int = 0,
    record_file: Path | None = None,
) -> Path:
    """Create a small executable ``brik64`` Python shim in ``bin_dir``."""
    bin_dir.mkdir(parents=True, exist_ok=True)
    shim_path = bin_dir / "brik64"
    script = f"""#!{sys.executable}
import hashlib
import json
import sys
from pathlib import Path

args = sys.argv[1:]
record_file = {str(record_file)!r}
if record_file != "None":
    with open(record_file, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(args) + "\\n")

if args[:1] == ["version"]:
    payload = {{
        "name": "@brik64/cli",
        "version": "0.1.0",
        "license": "UNLICENSED",
        "engine": {{
            "kind": "none" if {engine_fingerprint!r} is None else "local-adapter",
            "mode": "stub" if {engine_fingerprint!r} is None else "configured",
            "fingerprint": {engine_fingerprint!r},
        }},
    }}
    print(json.dumps(payload))
    sys.exit(0)

if args[:2] == ["logic", "import"]:
    logic_id = args[2]
    dest = Path(".")
    ref = "bc57c0e"
    if "--dest" in args:
        dest = Path(args[args.index("--dest") + 1])
    if "--ref" in args:
        ref = args[args.index("--ref") + 1]
    if {import_exit} != 0:
        sys.stderr.write("simulated import failure\\n")
        print(json.dumps({{"error": "import_failed", "id": logic_id, "ref": ref}}))
        sys.exit({import_exit})
    dest.mkdir(parents=True, exist_ok=True)
    pcd_name = logic_id.split("/")[-1] + ".pcd"
    pcd_path = dest / pcd_name
    content = f"// shim pcd for {{logic_id}} @ {{ref}}\\n".encode("utf-8")
    pcd_path.write_bytes(content)
    digest = hashlib.sha256(content).hexdigest()
    print(json.dumps({{
        "ref": ref,
        "id": logic_id,
        "pcd": pcd_name,
        "sha256": digest,
        "verified": True,
        "destination": str(pcd_path),
        "dry_run": False,
        "action": "written",
    }}))
    sys.exit(0)

if args[:2] == ["logic", "verify"]:
    pcd_file = Path(args[2])
    logic_id = args[args.index("--id") + 1] if "--id" in args else "unknown"
    ref = args[args.index("--ref") + 1] if "--ref" in args else "bc57c0e"
    actual = hashlib.sha256(pcd_file.read_bytes()).hexdigest() if pcd_file.exists() else ""
    print(json.dumps({{
        "mode": "local-file",
        "ref": ref,
        "id": logic_id,
        "file": str(pcd_file),
        "expected_sha256": actual,
        "actual_sha256": actual,
        "verified": {verify_flag!r},
    }}))
    sys.exit({verify_exit})

if args[:1] == ["check"]:
    pcd_file = args[1]
    status = "PASS" if {check_exit} == 0 else "REJECT"
    print(json.dumps({{
        "file": pcd_file,
        "status": status,
        "exit_code": {check_exit},
    }}))
    sys.exit({check_exit})

sys.stderr.write(f"unexpected args: {{args}}\\n")
sys.exit(2)
"""
    shim_path.write_text(script, encoding="utf-8")
    shim_path.chmod(shim_path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return shim_path


def test_missing_cli_writes_honest_log_and_exits_2(tmp_path: Path) -> None:
    log_path = tmp_path / "logs" / "brik64_validate.json"
    dest_dir = tmp_path / "logics"
    stderr_buf = io.StringIO()

    rc, payload = run_validate_logics(
        dest_dir=dest_dir,
        log_path=log_path,
        env={"PATH": str(tmp_path / "empty_bin")},
        stderr_stream=stderr_buf,
    )

    assert rc == EXIT_CLI_MISSING
    assert "not found" in stderr_buf.getvalue().lower()
    assert "not performed" in stderr_buf.getvalue().lower()
    assert log_path.is_file()

    disk_payload = json.loads(log_path.read_text(encoding="utf-8"))
    assert disk_payload == payload
    assert disk_payload["cli_found"] is False
    assert disk_payload["validation_performed"] is False
    assert disk_payload["status"] == "not_performed"
    assert disk_payload["check_status"] == "not_run"
    assert disk_payload["manifest_path"] is None
    assert not (dest_dir / "MANIFEST.sha256").exists()


def test_non_executable_cli_path_treated_as_missing(tmp_path: Path) -> None:
    fake_cli = tmp_path / "brik64_not_exec"
    fake_cli.write_text("#!/bin/sh\necho hi\n", encoding="utf-8")
    fake_cli.chmod(0o644)

    log_path = tmp_path / "logs" / "brik64_validate.json"
    stderr_buf = io.StringIO()
    rc, payload = run_validate_logics(
        cli_path=str(fake_cli),
        dest_dir=tmp_path / "logics",
        log_path=log_path,
        env={"PATH": ""},
        stderr_stream=stderr_buf,
    )

    assert rc == EXIT_CLI_MISSING
    assert payload["cli_found"] is False
    assert payload["validation_performed"] is False


def test_default_happy_path_with_shim_no_check_configured(tmp_path: Path) -> None:
    bin_dir = tmp_path / "bin"
    record_file = tmp_path / "calls.jsonl"
    _write_brik64_shim(bin_dir, engine_fingerprint=None, record_file=record_file)

    dest_dir = tmp_path / "logics"
    log_path = tmp_path / "logs" / "brik64_validate.json"
    env = {"PATH": f"{bin_dir}{os.pathsep}{os.environ.get('PATH', '')}"}

    rc, payload = run_validate_logics(
        dest_dir=dest_dir,
        log_path=log_path,
        env=env,
    )

    assert rc == EXIT_OK
    assert payload["cli_found"] is True
    assert payload["validation_performed"] is True
    assert payload["status"] == "ok"
    assert payload["ref"] == DEFAULT_LOGIC_REF
    assert payload["logics_requested"] == list(DEFAULT_LOGIC_IDS)
    assert payload["logics_requested"] == ["science/laboratory/window_accept"]
    assert payload["engine_fingerprint"] is None
    assert payload["engine_fingerprint_note"] == "no engine fingerprint"
    assert payload["version"]["json"]["name"] == "@brik64/cli"
    assert payload["check_status"] == "not_run"
    assert payload["check_reason"] == "no configured origin or engine adapter"
    assert payload["checks"] == []

    pcd_file = dest_dir / "window_accept.pcd"
    assert pcd_file.is_file()
    expected_sha = hashlib.sha256(pcd_file.read_bytes()).hexdigest()

    manifest = dest_dir / "MANIFEST.sha256"
    assert manifest.is_file()
    manifest_text = manifest.read_text(encoding="utf-8")
    assert expected_sha in manifest_text
    assert "window_accept.pcd" in manifest_text
    assert "science/laboratory/window_accept" in manifest_text
    assert DEFAULT_LOGIC_REF in manifest_text

    # Confirm check was never invoked and explicit --ref was always passed.
    calls = [json.loads(line) for line in record_file.read_text(encoding="utf-8").splitlines()]
    assert calls[0] == ["version", "--json"]
    assert calls[1][:3] == ["logic", "import", "science/laboratory/window_accept"]
    assert "--ref" in calls[1]
    assert calls[1][calls[1].index("--ref") + 1] == DEFAULT_LOGIC_REF
    assert calls[2][:2] == ["logic", "verify"]
    assert "--ref" in calls[2]
    assert calls[2][calls[2].index("--ref") + 1] == DEFAULT_LOGIC_REF
    assert all(c[0] != "check" for c in calls)


def test_check_runs_when_endpoint_configured_and_never_logs_secret(tmp_path: Path) -> None:
    bin_dir = tmp_path / "bin"
    record_file = tmp_path / "calls.jsonl"
    _write_brik64_shim(
        bin_dir,
        engine_fingerprint="fp-test-1234",
        check_exit=0,
        record_file=record_file,
    )

    log_path = tmp_path / "logs" / "brik64_validate.json"
    env = {
        "PATH": str(bin_dir),
        "BRIK64_CHECK_ORIGIN": "https://check.example.invalid",
        "BRIK64_CHECK_KEY": "super-secret-token-never-log",
    }

    rc, payload = run_validate_logics(
        dest_dir=tmp_path / "logics",
        log_path=log_path,
        env=env,
    )

    assert rc == EXIT_OK
    assert payload["engine_fingerprint"] == "fp-test-1234"
    assert payload["engine_fingerprint_note"] == "present"
    assert payload["check_status"] == "pass"
    assert len(payload["checks"]) == 1
    assert payload["checks"][0]["status"] == "pass"

    raw_log = log_path.read_text(encoding="utf-8")
    assert "super-secret-token-never-log" not in raw_log


def test_check_reject_via_engine_returns_failure_and_does_not_fake_pass(tmp_path: Path) -> None:
    bin_dir = tmp_path / "bin"
    _write_brik64_shim(bin_dir, check_exit=1)

    rc, payload = run_validate_logics(
        dest_dir=tmp_path / "logics",
        log_path=tmp_path / "logs" / "brik64_validate.json",
        engine="/opt/local-engine-adapter",
        env={"PATH": str(bin_dir)},
    )

    assert rc == EXIT_VALIDATION_FAILED
    assert payload["status"] == "failed"
    assert payload["check_status"] == "failed"
    assert payload["checks"][0]["status"] == "reject"
    assert payload["checks"][0]["result"]["returncode"] == 1


def test_verify_failure_returns_nonzero(tmp_path: Path) -> None:
    bin_dir = tmp_path / "bin"
    _write_brik64_shim(bin_dir, verify_exit=1, verify_flag=False)

    rc, payload = run_validate_logics(
        dest_dir=tmp_path / "logics",
        log_path=tmp_path / "logs" / "brik64_validate.json",
        env={"PATH": str(bin_dir)},
    )

    assert rc == EXIT_VALIDATION_FAILED
    assert payload["status"] == "failed"
    assert payload["logics"][0]["import_ok"] is True
    assert payload["logics"][0]["verify_ok"] is False


def test_import_failure_returns_nonzero(tmp_path: Path) -> None:
    bin_dir = tmp_path / "bin"
    _write_brik64_shim(bin_dir, import_exit=3)

    rc, payload = run_validate_logics(
        dest_dir=tmp_path / "logics",
        log_path=tmp_path / "logs" / "brik64_validate.json",
        env={"PATH": str(bin_dir)},
    )

    assert rc == EXIT_VALIDATION_FAILED
    assert payload["status"] == "failed"
    assert payload["logics"][0]["import_ok"] is False
    assert payload["logics"][0]["verify"] is None
    assert payload["manifest_path"] is None


def test_extra_logic_id_and_source_dir_via_cli_main(tmp_path: Path, capsys) -> None:
    bin_dir = tmp_path / "bin"
    record_file = tmp_path / "calls.jsonl"
    shim = _write_brik64_shim(bin_dir, record_file=record_file)
    fake_source = tmp_path / "local-logic-checkout"
    fake_source.mkdir()

    dest_dir = tmp_path / "logics"
    log_path = tmp_path / "logs" / "custom_validate.json"

    rc = cli_main(
        [
            "validate-logics",
            "--cli",
            str(shim),
            "--logic-id",
            "science/laboratory/blank_subtract",
            "--ref",
            "af2a36be",
            "--source",
            str(fake_source),
            "--dest",
            str(dest_dir),
            "--log-path",
            str(log_path),
            "--offline",
        ]
    )

    assert rc == EXIT_OK
    captured = capsys.readouterr()
    summary = json.loads(captured.out)
    assert summary["cli_found"] is True
    assert summary["status"] == "ok"
    assert summary["check_status"] == "not_run"

    disk = json.loads(log_path.read_text(encoding="utf-8"))
    assert disk["logics_requested"] == [
        "science/laboratory/window_accept",
        "science/laboratory/blank_subtract",
    ]
    assert disk["source"] == str(fake_source.resolve())
    manifest_text = (dest_dir / "MANIFEST.sha256").read_text(encoding="utf-8")
    assert "window_accept.pcd" in manifest_text
    assert "blank_subtract.pcd" in manifest_text

    calls = [json.loads(line) for line in record_file.read_text(encoding="utf-8").splitlines()]
    import_calls = [c for c in calls if c[:2] == ["logic", "import"]]
    assert len(import_calls) == 2
    for call in import_calls:
        assert "--source" in call
        assert "--offline" in call
