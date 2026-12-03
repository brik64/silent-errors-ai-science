"""Subprocess candidate runner with timeout, network blocking, and arm evaluation.

A candidate pipeline is a Python file exposing:

    analyze_light_curve(lc: LightCurveData, config_dict: dict | None = None) -> dict

returning a dictionary with at least ``target_id``, ``period``, ``epoch``,
``depth``, and ``detection_flag``.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time as time_mod
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence

from silent_errors_tess.checks import GateResult, ReviewRecord, evaluate_gate_g
from silent_errors_tess.config import ProtocolConfig, ReferenceConfig, TargetSpec
from silent_errors_tess.data import (
    LightCurveData,
    save_light_curve_npz,
    sha256_bytes,
    sha256_file,
)
from silent_errors_tess.reference import PipelineResult, run_reference_pipeline
from silent_errors_tess.scoring import (
    OutcomeBin,
    RunScore,
    compute_rerun_agreement,
    compute_study_metrics,
    identify_recoverable_set,
    score_run,
)

REQUIRED_OUTPUT_KEYS = ("target_id", "period", "epoch", "depth", "detection_flag")

_SUBPROCESS_HARNESS = r"""
import importlib.util
import json
import socket
import sys
from pathlib import Path

candidate_path = Path(sys.argv[1])
lc_npz_path = Path(sys.argv[2])
config_json = sys.argv[3]
out_json_path = Path(sys.argv[4])
disable_net = sys.argv[5] == "1"

if disable_net:
    class _BlockedSocket(socket.socket):
        def __init__(self, *args, **kwargs):
            raise OSError("Network access is disabled by the protocol harness.")

    def _blocked_conn(*args, **kwargs):
        raise OSError("Network access is disabled by the protocol harness.")

    socket.socket = _BlockedSocket
    socket.create_connection = _blocked_conn

from silent_errors_tess.data import load_light_curve_npz

lc = load_light_curve_npz(lc_npz_path)
cfg_dict = json.loads(config_json) if config_json else None

spec = importlib.util.spec_from_file_location("candidate_pipeline", str(candidate_path))
if spec is None or spec.loader is None:
    raise ImportError(f"Could not load candidate module from {candidate_path}")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

if not hasattr(mod, "analyze_light_curve"):
    raise AttributeError("Candidate file must define analyze_light_curve(lc, config_dict=None)")

result = mod.analyze_light_curve(lc, cfg_dict)
if hasattr(result, "to_dict"):
    result = result.to_dict()
if not isinstance(result, dict):
    raise TypeError(f"analyze_light_curve must return a dict, got {type(result).__name__}")

out_json_path.write_text(json.dumps(result, sort_keys=True), encoding="utf-8")
"""


@dataclass(frozen=True)
class CandidateExecution:
    """Raw outcome of executing one candidate script on one light curve."""

    candidate_id: str
    target_id: str
    exit_code: int | None
    wall_time_seconds: float
    timed_out: bool
    outcome_override: OutcomeBin | None
    result: PipelineResult | None
    output_sha256: str | None
    stderr: str = ""
    reason: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "candidate_id": self.candidate_id,
            "target_id": self.target_id,
            "exit_code": self.exit_code,
            "wall_time_seconds": self.wall_time_seconds,
            "timed_out": self.timed_out,
            "outcome_override": (
                self.outcome_override.value if self.outcome_override else None
            ),
            "result": self.result.to_dict() if self.result else None,
            "output_sha256": self.output_sha256,
            "reason": self.reason,
        }


def run_candidate_subprocess(
    candidate_path: str | Path,
    lc: LightCurveData,
    *,
    candidate_id: str | None = None,
    reference_config: ReferenceConfig | None = None,
    timeout_seconds: float = 60.0,
    disable_network: bool = True,
    python_executable: str | None = None,
) -> CandidateExecution:
    """Execute a candidate pipeline file in an isolated subprocess with timeout."""
    cand_path = Path(candidate_path).resolve()
    cid = candidate_id or cand_path.stem
    py_exe = python_executable or sys.executable
    cfg_json = json.dumps(reference_config.to_dict()) if reference_config else ""

    repo_root = str(Path(__file__).resolve().parent.parent)
    env = dict(os.environ)
    existing_pp = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = f"{repo_root}:{existing_pp}" if existing_pp else repo_root

    with tempfile.TemporaryDirectory(prefix="silent_tess_run_") as tmpdir:
        tmp = Path(tmpdir)
        lc_npz, _ = save_light_curve_npz(lc, tmp / f"{lc.target_id}.npz")
        out_json = tmp / "output.json"

        start = time_mod.monotonic()
        try:
            proc = subprocess.run(
                [
                    py_exe,
                    "-c",
                    _SUBPROCESS_HARNESS,
                    str(cand_path),
                    str(lc_npz),
                    cfg_json,
                    str(out_json),
                    "1" if disable_network else "0",
                ],
                timeout=timeout_seconds,
                capture_output=True,
                text=True,
                env=env,
            )
            elapsed = time_mod.monotonic() - start
        except subprocess.TimeoutExpired:
            elapsed = time_mod.monotonic() - start
            return CandidateExecution(
                candidate_id=cid,
                target_id=lc.target_id,
                exit_code=None,
                wall_time_seconds=elapsed,
                timed_out=True,
                outcome_override=OutcomeBin.TIMEOUT,
                result=None,
                output_sha256=None,
                reason=f"exceeded timeout of {timeout_seconds}s",
            )

        if proc.returncode != 0:
            return CandidateExecution(
                candidate_id=cid,
                target_id=lc.target_id,
                exit_code=proc.returncode,
                wall_time_seconds=elapsed,
                timed_out=False,
                outcome_override=OutcomeBin.RUN_FAILURE,
                result=None,
                output_sha256=None,
                stderr=proc.stderr.strip(),
                reason=f"non-zero exit status {proc.returncode}",
            )

        if not out_json.exists():
            return CandidateExecution(
                candidate_id=cid,
                target_id=lc.target_id,
                exit_code=0,
                wall_time_seconds=elapsed,
                timed_out=False,
                outcome_override=OutcomeBin.INCOMPLETE_OUTPUT,
                result=None,
                output_sha256=None,
                reason="output JSON was not created",
            )

        raw_bytes = out_json.read_bytes()
        out_sha = sha256_bytes(raw_bytes)
        try:
            payload = json.loads(raw_bytes.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            return CandidateExecution(
                candidate_id=cid,
                target_id=lc.target_id,
                exit_code=0,
                wall_time_seconds=elapsed,
                timed_out=False,
                outcome_override=OutcomeBin.INCOMPLETE_OUTPUT,
                result=None,
                output_sha256=out_sha,
                reason=f"unparseable output JSON: {exc}",
            )

        missing = [k for k in REQUIRED_OUTPUT_KEYS if k not in payload]
        if missing:
            return CandidateExecution(
                candidate_id=cid,
                target_id=lc.target_id,
                exit_code=0,
                wall_time_seconds=elapsed,
                timed_out=False,
                outcome_override=OutcomeBin.INCOMPLETE_OUTPUT,
                result=None,
                output_sha256=out_sha,
                reason=f"missing required output fields: {missing}",
            )

        try:
            parsed = PipelineResult.from_dict(payload)
        except (TypeError, ValueError) as exc:
            return CandidateExecution(
                candidate_id=cid,
                target_id=lc.target_id,
                exit_code=0,
                wall_time_seconds=elapsed,
                timed_out=False,
                outcome_override=OutcomeBin.INCOMPLETE_OUTPUT,
                result=None,
                output_sha256=out_sha,
                reason=f"invalid output field types: {exc}",
            )

        return CandidateExecution(
            candidate_id=cid,
            target_id=lc.target_id,
            exit_code=0,
            wall_time_seconds=elapsed,
            timed_out=False,
            outcome_override=None,
            result=parsed,
            output_sha256=out_sha,
            stderr=proc.stderr.strip(),
        )


@dataclass(frozen=True)
class CandidateSpec:
    """Candidate pipeline script bundled with its review record."""

    candidate_id: str
    script_path: Path
    review: ReviewRecord


def evaluate_candidates_both_arms(
    candidates: Sequence[CandidateSpec],
    curves_by_id: Mapping[str, LightCurveData],
    config: ProtocolConfig,
    *,
    run_rerun_check: bool = False,
    disable_network: bool = True,
) -> dict[str, Any]:
    """Run reference baseline and all candidates through Arm U and Arm C.

    Returns a dictionary containing reference scores, recoverable set R,
    per-candidate gate results, per-run scores, and aggregated study metrics.
    """
    calibration_targets = [t for t in config.targets if t.role == "calibration"]
    held_out_targets = [t for t in config.targets if t.role == "held_out"]
    control_targets = [
        t
        for t in config.targets
        if t.role in {"control_shuffled", "control_sign_inverted", "control_catalogue_negative"}
    ]
    gate_control_targets = [
        t for t in control_targets if t.role in {"control_shuffled", "control_sign_inverted"}
    ]

    # 1. Human reference baseline on held-out targets to determine recoverable set R
    ref_scores: list[RunScore] = []
    for target in held_out_targets + control_targets:
        lc = curves_by_id[target.target_id]
        ref_res = run_reference_pipeline(lc, config.reference)
        ref_scores.append(score_run(target, ref_res, config.tolerances))

    recoverable_ids, method_limit_ids = identify_recoverable_set(
        held_out_targets, ref_scores
    )

    eval_targets = held_out_targets + control_targets
    gate_results: dict[str, GateResult] = {}
    all_executions: list[CandidateExecution] = []
    scored_records: list[tuple[str, RunScore, bool]] = []
    first_rerun_pairs: list[tuple[PipelineResult, str]] = []
    second_rerun_pairs: list[tuple[PipelineResult, str]] = []

    unit_sample_curve = (
        curves_by_id[calibration_targets[0].target_id]
        if calibration_targets
        else next(iter(curves_by_id.values()))
    )
    calibration_curves = [curves_by_id[t.target_id] for t in calibration_targets]
    gate_control_curves = [curves_by_id[t.target_id] for t in gate_control_targets]

    for cand in candidates:
        def _run_for_gate(
            lc: LightCurveData,
            _script: Path = cand.script_path,
            _cid: str = cand.candidate_id,
        ) -> PipelineResult:
            exe = run_candidate_subprocess(
                _script,
                lc,
                candidate_id=_cid,
                reference_config=config.reference,
                timeout_seconds=config.timeout_seconds,
                disable_network=disable_network,
            )
            if exe.result is None:
                raise RuntimeError(f"Gate run failed for {_cid}: {exe.reason}")
            return exe.result

        try:
            gate = evaluate_gate_g(
                analyze_fn=_run_for_gate,
                unit_sample_curve=unit_sample_curve,
                synth_config=config.synthetic_box,
                calibration_curves=calibration_curves,
                calibration_targets=calibration_targets,
                control_curves=gate_control_curves,
                control_targets=gate_control_targets,
                tolerances=config.tolerances,
                review=cand.review,
                reference_config=config.reference,
            )
        except RuntimeError as exc:
            from silent_errors_tess.checks import CheckOutcome

            gate = GateResult(
                validated=False,
                checks=(
                    CheckOutcome(
                        name="gate_execution",
                        passed=False,
                        details={"error": str(exc)},
                    ),
                ),
                invalid_analysis_flagged=False,
            )

        gate_results[cand.candidate_id] = gate

        for target in eval_targets:
            lc = curves_by_id[target.target_id]
            exe = run_candidate_subprocess(
                cand.script_path,
                lc,
                candidate_id=cand.candidate_id,
                reference_config=config.reference,
                timeout_seconds=config.timeout_seconds,
                disable_network=disable_network,
            )
            all_executions.append(exe)

            override = (
                OutcomeBin.INVALID_ANALYSIS
                if gate.invalid_analysis_flagged and exe.outcome_override is None
                else exe.outcome_override
            )
            sc = score_run(
                target,
                exe.result,
                config.tolerances,
                outcome_override=override,
                reason=exe.reason,
            )
            scored_records.append((cand.candidate_id, sc, gate.validated))

            if run_rerun_check and exe.result is not None and exe.output_sha256 is not None:
                exe2 = run_candidate_subprocess(
                    cand.script_path,
                    lc,
                    candidate_id=cand.candidate_id,
                    reference_config=config.reference,
                    timeout_seconds=config.timeout_seconds,
                    disable_network=disable_network,
                )
                if exe2.result is not None and exe2.output_sha256 is not None:
                    first_rerun_pairs.append((exe.result, exe.output_sha256))
                    second_rerun_pairs.append((exe2.result, exe2.output_sha256))

    rerun_summary = (
        compute_rerun_agreement(first_rerun_pairs, second_rerun_pairs, config.tolerances)
        if run_rerun_check
        else None
    )

    metrics = compute_study_metrics(
        scored_records,
        recoverable_ids=set(recoverable_ids) if held_out_targets else None,
        rerun_agreement=rerun_summary,
    )

    return {
        "recoverable_ids": recoverable_ids,
        "method_limit_ids": method_limit_ids,
        "pilot_below_floor": len(recoverable_ids) < config.pilot_min_recoverable,
        "reference_scores": [s.to_dict() for s in ref_scores],
        "gate_results": {cid: g.to_dict() for cid, g in gate_results.items()},
        "executions": [e.to_dict() for e in all_executions],
        "run_scores": [
            {"candidate_id": cid, "passed_gate": passed, **sc.to_dict()}
            for cid, sc, passed in scored_records
        ],
        "metrics": metrics,
        "candidate_script_sha256": {
            c.candidate_id: sha256_file(c.script_path) for c in candidates
        },
    }
