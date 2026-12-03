"""Public BRIK64 CLI integration for ``silent_errors_tess``.

Provides the ``validate-logics`` workflow step:
1. Resolve the ``brik64`` executable (``--cli`` or ``PATH``). When absent or not
   executable, emit a warning to stderr, write an honest ``cli_found: false`` log
   JSON under ``logs/``, and return exit code ``2`` without fabricating a pass.
2. Run ``brik64 version --json`` and archive the full JSON output including
   ``engine.fingerprint`` (recording ``"no engine fingerprint"`` when ``null``).
3. Run ``brik64 logic import`` and ``brik64 logic verify`` for the study's pinned
   logic set (default: ``science/laboratory/window_accept`` only) using an
   explicit ``--ref`` (default ``af2a36be``) or local ``--source <dir>``, and
   write ``logics/MANIFEST.sha256``.
4. Run ``brik64 check <file.pcd> --json`` only when ``--endpoint`` /
   ``BRIK64_CHECK_ORIGIN`` or ``--engine`` / ``BRIK64_ENGINE`` is configured.
   Otherwise do not invoke ``check`` and record ``check_status: "not_run"``.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

from silent_errors_tess.data import sha256_file

DEFAULT_LOGIC_IDS: tuple[str, ...] = ("science/laboratory/window_accept",)
DEFAULT_LOGIC_REF: str = "af2a36be"
DEFAULT_LOGIC_REF_FULL: str = "af2a36be02bbc924b18b9ccdb0e4f1f2eaa02703"
DEFAULT_DEST_DIR: str = "logics"
DEFAULT_LOG_PATH: str = "logs/brik64_validate.json"

EXIT_OK: int = 0
EXIT_VALIDATION_FAILED: int = 1
EXIT_CLI_MISSING: int = 2

_CHECK_EXIT_STATUS: dict[int, str] = {
    0: "pass",
    1: "reject",
    2: "usage_error",
    3: "inconclusive",
    4: "internal_error",
}


def resolve_brik64_cli(
    cli_path: str | None = None,
    *,
    env: Mapping[str, str] | None = None,
) -> str | None:
    """Resolve the ``brik64`` executable path, or return ``None`` if unavailable."""
    path_env = (env or os.environ).get("PATH")
    if cli_path is not None:
        candidate = Path(cli_path)
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate.resolve())
        # Fall back to PATH lookup only when no directory separator was given.
        if os.sep not in cli_path and (os.altsep is None or os.altsep not in cli_path):
            found = shutil.which(cli_path, path=path_env)
            if found and os.access(found, os.X_OK):
                return found
        return None

    found = shutil.which("brik64", path=path_env)
    if found and os.access(found, os.X_OK):
        return found
    return None


def _resolve_git_head(source_dir: Path) -> str | None:
    """Return the HEAD commit SHA of ``source_dir`` if it is a git checkout."""
    try:
        proc = subprocess.run(
            ["git", "-C", str(source_dir), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=False,
            timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode == 0:
        sha = proc.stdout.strip()
        if sha:
            return sha
    return None


def _run_cli_step(
    cmd: list[str],
    *,
    env: Mapping[str, str] | None = None,
    timeout: float = 60.0,
) -> dict[str, Any]:
    """Execute one CLI subprocess and capture stdout, stderr, exit code, and JSON."""
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        check=False,
        env=dict(env) if env is not None else None,
        timeout=timeout,
    )
    parsed: Any = None
    parse_error: str | None = None
    stdout_stripped = proc.stdout.strip()
    if stdout_stripped:
        try:
            parsed = json.loads(stdout_stripped)
        except json.JSONDecodeError as exc:
            parse_error = str(exc)
    return {
        "command": cmd,
        "returncode": proc.returncode,
        "stdout": proc.stdout,
        "stderr": proc.stderr,
        "json": parsed,
        "json_parse_error": parse_error,
    }


def _write_log(log_path: Path, payload: dict[str, Any]) -> Path:
    """Write ``payload`` as deterministic JSON to ``log_path``."""
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return log_path


def _write_manifest(
    dest_dir: Path,
    entries: Sequence[dict[str, str]],
    *,
    ref: str,
    source_commit: str | None,
) -> Path:
    """Write ``MANIFEST.sha256`` inside ``dest_dir``."""
    dest_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = dest_dir / "MANIFEST.sha256"
    lines: list[str] = [
        "# BRIK64 imported logic manifest (SHA-256)",
        f"# ref={ref}",
    ]
    if source_commit:
        lines.append(f"# source_commit={source_commit}")
    for entry in entries:
        lines.append(f"# logic_id={entry['logic_id']} ref={entry['ref']}")
        lines.append(f"{entry['sha256']}  {entry['filename']}")
    manifest_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return manifest_path


def _build_logic_id_list(
    extra_logic_ids: Sequence[str] | None,
    *,
    include_defaults: bool = True,
) -> list[str]:
    """Combine default study logics with any extra ``--logic-id`` values."""
    ordered: list[str] = []
    if include_defaults:
        ordered.extend(DEFAULT_LOGIC_IDS)
    if extra_logic_ids:
        for item in extra_logic_ids:
            cleaned = item.strip()
            if cleaned and cleaned not in ordered:
                ordered.append(cleaned)
    return ordered


def run_validate_logics(
    *,
    cli_path: str | None = None,
    logic_ids: Sequence[str] | None = None,
    include_defaults: bool = True,
    ref: str = DEFAULT_LOGIC_REF,
    source: str | None = None,
    dest_dir: str | Path = DEFAULT_DEST_DIR,
    log_path: str | Path = DEFAULT_LOG_PATH,
    endpoint: str | None = None,
    engine: str | None = None,
    offline: bool = False,
    force: bool = False,
    env: Mapping[str, str] | None = None,
    stderr_stream: Any = None,
) -> tuple[int, dict[str, Any]]:
    """Run the BRIK64 CLI validation step and write a structured audit log.

    Returns ``(exit_code, log_payload)``.
    """
    active_env = dict(os.environ if env is None else env)
    err = sys.stderr if stderr_stream is None else stderr_stream

    requested_logics = _build_logic_id_list(logic_ids, include_defaults=include_defaults)
    dest = Path(dest_dir)
    log_file = Path(log_path)
    timestamp_utc = datetime.now(timezone.utc).isoformat(timespec="seconds")

    source_path: str | None = str(Path(source).resolve()) if source else None
    source_commit: str | None = (
        _resolve_git_head(Path(source)) if source else None
    )

    resolved_cli = resolve_brik64_cli(cli_path, env=active_env)
    if resolved_cli is None:
        warning = (
            "WARNING: brik64 CLI executable not found or not executable; "
            f"validation was not performed. Log written to {log_file}."
        )
        print(warning, file=err)
        payload: dict[str, Any] = {
            "schema_version": "0.1.0",
            "timestamp_utc": timestamp_utc,
            "cli_found": False,
            "cli_requested": cli_path or "brik64",
            "cli_path": None,
            "validation_performed": False,
            "status": "not_performed",
            "reason": "brik64 CLI executable not found or not executable",
            "ref": ref,
            "source": source_path,
            "source_commit": source_commit,
            "dest_dir": str(dest),
            "logics_requested": requested_logics,
            "version": None,
            "engine_fingerprint": None,
            "engine_fingerprint_note": "validation not performed",
            "logics": [],
            "manifest_path": None,
            "check_status": "not_run",
            "check_reason": "brik64 CLI executable not found or not executable",
            "checks": [],
        }
        _write_log(log_file, payload)
        return EXIT_CLI_MISSING, payload

    dest.mkdir(parents=True, exist_ok=True)
    log_file.parent.mkdir(parents=True, exist_ok=True)

    # 1. brik64 version --json
    version_step = _run_cli_step([resolved_cli, "version", "--json"], env=active_env)
    version_json = version_step["json"] if isinstance(version_step["json"], dict) else None
    engine_info = version_json.get("engine") if isinstance(version_json, dict) else None
    engine_fingerprint = (
        engine_info.get("fingerprint") if isinstance(engine_info, dict) else None
    )
    if engine_fingerprint is None:
        engine_fingerprint_note = "no engine fingerprint"
    else:
        engine_fingerprint_note = "present"

    overall_failed = version_step["returncode"] != 0 or version_json is None

    # 2. brik64 logic import + brik64 logic verify
    logic_records: list[dict[str, Any]] = []
    manifest_entries: list[dict[str, str]] = []
    imported_pcd_paths: list[tuple[str, Path]] = []

    for logic_id in requested_logics:
        import_cmd = [
            resolved_cli,
            "logic",
            "import",
            logic_id,
            "--dest",
            str(dest),
            "--ref",
            ref,
            "--json",
        ]
        if source_path:
            import_cmd.extend(["--source", source_path])
        if offline:
            import_cmd.append("--offline")
        if force:
            import_cmd.append("--force")

        import_step = _run_cli_step(import_cmd, env=active_env)
        import_json = import_step["json"] if isinstance(import_step["json"], dict) else None

        pcd_path: Path | None = None
        if import_json and isinstance(import_json.get("destination"), str):
            pcd_path = Path(import_json["destination"])
        else:
            candidate_pcd = dest / f"{logic_id.split('/')[-1]}.pcd"
            if candidate_pcd.exists():
                pcd_path = candidate_pcd

        import_ok = (
            import_step["returncode"] == 0
            and pcd_path is not None
            and pcd_path.is_file()
        )
        if not import_ok:
            overall_failed = True

        verify_step: dict[str, Any] | None = None
        verify_ok = False
        local_sha256: str | None = None

        if pcd_path is not None and pcd_path.is_file():
            local_sha256 = sha256_file(pcd_path)
            manifest_entries.append(
                {
                    "logic_id": logic_id,
                    "ref": source_commit or ref,
                    "filename": pcd_path.name,
                    "sha256": local_sha256,
                }
            )
            imported_pcd_paths.append((logic_id, pcd_path))

            verify_cmd = [
                resolved_cli,
                "logic",
                "verify",
                str(pcd_path),
                "--id",
                logic_id,
                "--ref",
                ref,
                "--json",
            ]
            if source_path:
                verify_cmd.extend(["--source", source_path])
            if offline:
                verify_cmd.append("--offline")

            verify_step = _run_cli_step(verify_cmd, env=active_env)
            verify_json = (
                verify_step["json"] if isinstance(verify_step["json"], dict) else None
            )
            verified_flag = (
                verify_json.get("verified") if isinstance(verify_json, dict) else None
            )
            verify_ok = verify_step["returncode"] == 0 and (verified_flag is not False)
            if not verify_ok:
                overall_failed = True
        else:
            overall_failed = True

        logic_records.append(
            {
                "logic_id": logic_id,
                "ref": ref,
                "source_commit": source_commit,
                "pcd_path": str(pcd_path) if pcd_path else None,
                "local_sha256": local_sha256,
                "import": import_step,
                "import_ok": import_ok,
                "verify": verify_step,
                "verify_ok": verify_ok,
            }
        )

    manifest_path: str | None = None
    if manifest_entries:
        written_manifest = _write_manifest(
            dest,
            manifest_entries,
            ref=ref,
            source_commit=source_commit,
        )
        manifest_path = str(written_manifest)

    # 3. Optional brik64 check (only when origin or local engine adapter is configured)
    effective_endpoint = endpoint or active_env.get("BRIK64_CHECK_ORIGIN") or None
    effective_engine = engine or active_env.get("BRIK64_ENGINE") or None

    check_records: list[dict[str, Any]] = []
    if not effective_endpoint and not effective_engine:
        check_status = "not_run"
        check_reason: str | None = "no configured origin or engine adapter"
    elif not imported_pcd_paths:
        check_status = "not_run"
        check_reason = "no imported .pcd files available to check"
    else:
        check_reason = None
        all_checks_passed = True
        for logic_id, pcd_path in imported_pcd_paths:
            check_cmd = [resolved_cli, "check", str(pcd_path), "--json"]
            if endpoint:
                check_cmd.extend(["--endpoint", endpoint])
            if engine:
                check_cmd.extend(["--engine", engine])
            check_step = _run_cli_step(check_cmd, env=active_env)
            rc = int(check_step["returncode"])
            step_status = _CHECK_EXIT_STATUS.get(rc, "error")
            if rc != 0:
                all_checks_passed = False
                overall_failed = True
            check_records.append(
                {
                    "logic_id": logic_id,
                    "pcd_path": str(pcd_path),
                    "status": step_status,
                    "result": check_step,
                }
            )
        check_status = "pass" if all_checks_passed else "failed"

    final_status = "failed" if overall_failed else "ok"
    exit_code = EXIT_VALIDATION_FAILED if overall_failed else EXIT_OK

    payload = {
        "schema_version": "0.1.0",
        "timestamp_utc": timestamp_utc,
        "cli_found": True,
        "cli_requested": cli_path or "brik64",
        "cli_path": resolved_cli,
        "validation_performed": True,
        "status": final_status,
        "ref": ref,
        "source": source_path,
        "source_commit": source_commit,
        "dest_dir": str(dest),
        "logics_requested": requested_logics,
        "version": version_step,
        "engine_fingerprint": engine_fingerprint,
        "engine_fingerprint_note": engine_fingerprint_note,
        "logics": logic_records,
        "manifest_path": manifest_path,
        "check_configured": {
            "endpoint_configured": bool(effective_endpoint),
            "engine_configured": bool(effective_engine),
        },
        "check_status": check_status,
        "check_reason": check_reason,
        "checks": check_records,
    }
    _write_log(log_file, payload)
    return exit_code, payload
