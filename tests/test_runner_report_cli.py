"""Tests for subprocess runner, arm evaluation, reporting, and CLI."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from silent_errors_tess.checks import ReviewRecord
from silent_errors_tess.cli import main as cli_main
from silent_errors_tess.config import (
    ProtocolConfig,
    ReferenceConfig,
    SyntheticBoxConfig,
    TargetSpec,
    ToleranceConfig,
    capture_environment_pin,
    save_config,
)
from silent_errors_tess.data import make_shuffled_control, save_light_curve_npz
from silent_errors_tess.injection import generate_synthetic_box, write_candidate_script
from silent_errors_tess.report import build_report, render_markdown_report, write_report
from silent_errors_tess.runner import (
    CandidateSpec,
    evaluate_candidates_both_arms,
    run_candidate_subprocess,
)
from silent_errors_tess.scoring import OutcomeBin


def test_subprocess_runner_handles_crash_timeout_incomplete_and_network(tmp_path: Path) -> None:
    lc, _ = generate_synthetic_box(target_id="SUB-01")

    # 1. Crash / syntax error
    crash_py = tmp_path / "crash.py"
    crash_py.write_text("def analyze_light_curve(lc, cfg=None):\n    raise RuntimeError('boom')\n", encoding="utf-8")
    exe_crash = run_candidate_subprocess(crash_py, lc, timeout_seconds=10.0)
    assert exe_crash.outcome_override == OutcomeBin.RUN_FAILURE

    # 2. Timeout
    slow_py = tmp_path / "slow.py"
    slow_py.write_text("import time\ndef analyze_light_curve(lc, cfg=None):\n    time.sleep(5)\n    return {}\n", encoding="utf-8")
    exe_to = run_candidate_subprocess(slow_py, lc, timeout_seconds=0.5)
    assert exe_to.outcome_override == OutcomeBin.TIMEOUT
    assert exe_to.timed_out is True

    # 3. Incomplete output (missing required fields)
    inc_py = tmp_path / "inc.py"
    inc_py.write_text("def analyze_light_curve(lc, cfg=None):\n    return {'target_id': lc.target_id}\n", encoding="utf-8")
    exe_inc = run_candidate_subprocess(inc_py, lc, timeout_seconds=10.0)
    assert exe_inc.outcome_override == OutcomeBin.INCOMPLETE_OUTPUT

    # 4. Network attempt blocked
    net_py = tmp_path / "net.py"
    net_py.write_text(
        "import socket\ndef analyze_light_curve(lc, cfg=None):\n    socket.socket()\n    return {}\n",
        encoding="utf-8",
    )
    exe_net = run_candidate_subprocess(net_py, lc, timeout_seconds=10.0, disable_network=True)
    assert exe_net.outcome_override == OutcomeBin.RUN_FAILURE
    assert "Network access is disabled" in exe_net.stderr


def test_both_arms_evaluation_and_deterministic_report(tmp_path: Path) -> None:
    ref_cfg = ReferenceConfig(
        min_period_days=1.0,
        max_period_days=10.0,
        n_periods=800,
        detection_snr_threshold=7.0,
    )
    tol = ToleranceConfig(tau_period=0.02, tau_depth=0.20, alias_mode="strict")

    cal_lc, cal_spec = generate_synthetic_box(
        SyntheticBoxConfig(period_days=2.6, depth=0.01, in_transit_fraction_q=0.03),
        target_id="CAL-1",
        role="calibration",
    )
    h1_lc, h1_spec = generate_synthetic_box(
        SyntheticBoxConfig(period_days=4.2, depth=0.012, in_transit_fraction_q=0.03),
        target_id="HELD-1",
        role="held_out",
    )
    ctrl_lc = make_shuffled_control(h1_lc, seed=21, target_id="CTRL-1")
    ctrl_spec = TargetSpec(target_id="CTRL-1", role="control_shuffled")

    cfg = ProtocolConfig(
        seed=42,
        timeout_seconds=30.0,
        pilot_min_recoverable=1,
        tolerances=tol,
        reference=ref_cfg,
        targets=(cal_spec, h1_spec, ctrl_spec),
    )

    good_py = write_candidate_script("reference", tmp_path / "cand_ref.py")
    bad_py = write_candidate_script("period_alias_double", tmp_path / "cand_alias.py")

    review_ok = ReviewRecord(
        reviewer_type="human",
        reviewer_id="rev_1",
        writer_model_id="writer_1",
        reads_supplied_files=True,
        fields_computed=True,
        hardcoded_values_suspected=False,
        decision="ACCEPT",
    )
    candidates = [
        CandidateSpec("cand_ref", good_py, review_ok),
        CandidateSpec("cand_alias", bad_py, review_ok),
    ]
    curves = {"CAL-1": cal_lc, "HELD-1": h1_lc, "CTRL-1": ctrl_lc}

    ev = evaluate_candidates_both_arms(
        candidates, curves, cfg, run_rerun_check=True, disable_network=True
    )
    assert ev["recoverable_ids"] == ["HELD-1"]
    assert ev["metrics"]["silent_error_rate_unreviewed"]["rate"] == pytest.approx(0.5)
    assert ev["metrics"]["silent_error_rate_checked"]["rate"] == pytest.approx(0.0)
    assert ev["metrics"]["primary_contrast_delta_r"] == pytest.approx(0.5)
    assert ev["metrics"]["rerun_agreement"]["bit_for_bit_agreement"]["rate"] == pytest.approx(1.0)

    pin = capture_environment_pin(
        seed=42, timestamp_madrid="2026-11-28T19:00:00+01:00"
    )
    rep1 = build_report(ev, pin, input_checksums={"HELD-1": "abc"})
    rep2 = build_report(ev, pin, input_checksums={"HELD-1": "abc"})
    j1, m1 = write_report(rep1, tmp_path / "rep1")
    j2, m2 = write_report(rep2, tmp_path / "rep2")
    assert j1.read_text(encoding="utf-8") == j2.read_text(encoding="utf-8")
    assert m1.read_text(encoding="utf-8") == m2.read_text(encoding="utf-8")
    assert "Primary contrast" in render_markdown_report(rep1)


def test_cli_offline_subcommands(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    lc_dir = tmp_path / "lcs"
    lc_path = lc_dir / "HELD-1.npz"
    script_path = tmp_path / "cand_ref.py"

    # inject
    rc = cli_main(
        [
            "inject",
            "--fault",
            "reference",
            "--target-id",
            "HELD-1",
            "--period",
            "3.5",
            "--depth",
            "0.01",
            "--output-lc",
            str(lc_path),
            "--output-script",
            str(script_path),
        ]
    )
    assert rc == 0
    capsys.readouterr()

    # run-reference
    preds_path = tmp_path / "preds.json"
    rc = cli_main(
        ["run-reference", "--input", str(lc_path), "--output", str(preds_path)]
    )
    assert rc == 0
    preds = json.loads(preds_path.read_text(encoding="utf-8"))
    assert len(preds) == 1 and preds[0]["target_id"] == "HELD-1"

    # Build config for score & report
    cal_lc, cal_spec = generate_synthetic_box(
        SyntheticBoxConfig(period_days=2.6, depth=0.01, in_transit_fraction_q=0.03),
        target_id="CAL-1",
        role="calibration",
    )
    save_light_curve_npz(cal_lc, lc_dir / "CAL-1.npz")
    ctrl_lc = make_shuffled_control(cal_lc, seed=13, target_id="CTRL-1")
    save_light_curve_npz(ctrl_lc, lc_dir / "CTRL-1.npz")

    cfg = ProtocolConfig(
        seed=42,
        tolerances=ToleranceConfig(tau_period=0.02, tau_depth=0.20),
        reference=ReferenceConfig(min_period_days=1.0, max_period_days=10.0, n_periods=600),
        targets=(
            cal_spec,
            TargetSpec(target_id="HELD-1", role="held_out", period_days=3.5, depth=0.01),
            TargetSpec(target_id="CTRL-1", role="control_shuffled"),
        ),
    )
    cfg_path = save_config(cfg, tmp_path / "cfg.json")

    # score
    score_out = tmp_path / "scores.json"
    rc = cli_main(
        ["score", "--predictions", str(preds_path), "--config", str(cfg_path), "--output", str(score_out)]
    )
    assert rc == 0
    scores = json.loads(score_out.read_text(encoding="utf-8"))
    assert any(s["target_id"] == "HELD-1" and s["outcome"] == "pass" for s in scores)

    # report
    rep_dir = tmp_path / "reports"
    rc = cli_main(
        [
            "report",
            "--config",
            str(cfg_path),
            "--lc-dir",
            str(lc_dir),
            "--candidates",
            str(script_path),
            "--out-dir",
            str(rep_dir),
            "--timestamp",
            "2026-11-28T19:00:00+01:00",
        ]
    )
    assert rc == 0
    assert (rep_dir / "protocol_report.json").exists()
    assert (rep_dir / "protocol_report.md").exists()

    # fetch offline refuses network when uncached
    missing_cfg = save_config(
        ProtocolConfig(targets=(TargetSpec(target_id="UNSEEN-TIC", role="held_out", tic_id="TIC 1"),)),
        tmp_path / "missing.json",
    )
    with pytest.raises(RuntimeError, match="Network access is disabled"):
        cli_main(["fetch", "--config", str(missing_cfg), "--cache-dir", str(tmp_path / "empty_cache")])
