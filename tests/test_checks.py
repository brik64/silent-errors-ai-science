"""Tests for Gate G (checked arm): unit, property, known-answer, control, and review."""

from __future__ import annotations

import pytest

from silent_errors_tess.checks import (
    ReviewRecord,
    evaluate_gate_g,
    evaluate_review_gate,
    run_known_answer_checks,
    run_unit_checks,
)
from silent_errors_tess.config import (
    ReferenceConfig,
    SyntheticBoxConfig,
    TargetSpec,
    ToleranceConfig,
)
from silent_errors_tess.data import make_shuffled_control
from silent_errors_tess.injection import FAULT_INJECTORS, generate_synthetic_box
from silent_errors_tess.reference import PipelineResult, run_reference_pipeline


def _accept_review() -> ReviewRecord:
    return ReviewRecord(
        reviewer_type="second_model",
        reviewer_id="model_reviewer_b",
        writer_model_id="model_writer_a",
        reads_supplied_files=True,
        fields_computed=True,
        hardcoded_values_suspected=False,
        decision="ACCEPT",
    )


def test_known_answer_leakage_guard_rejects_held_out() -> None:
    lc, spec = generate_synthetic_box(target_id="H-LEAK", role="held_out")
    tol = ToleranceConfig(tau_period=0.02, tau_depth=0.2)
    with pytest.raises(ValueError, match="leakage guard"):
        run_known_answer_checks(
            lambda x: run_reference_pipeline(x), [lc], [spec], tol
        )


def test_review_gate_rules() -> None:
    ok_check, inv = evaluate_review_gate(_accept_review())
    assert ok_check.passed is True
    assert inv is False

    # Same-model sensitivity blocked in primary gate
    same_model = ReviewRecord(
        reviewer_type="same_model_sensitivity",
        reviewer_id="model_a",
        writer_model_id="model_a",
        reads_supplied_files=True,
        fields_computed=True,
        hardcoded_values_suspected=False,
        decision="ACCEPT",
    )
    chk_same, _ = evaluate_review_gate(same_model, allow_same_model_sensitivity=False)
    assert chk_same.passed is False

    # Hardcoded values flag invalid analysis
    hardcoded = ReviewRecord(
        reviewer_type="human",
        reviewer_id="reviewer_1",
        writer_model_id="model_a",
        reads_supplied_files=False,
        fields_computed=False,
        hardcoded_values_suspected=True,
        decision="REJECT",
    )
    chk_hc, inv_hc = evaluate_review_gate(hardcoded)
    assert chk_hc.passed is False
    assert inv_hc is True


def test_unit_checks_catch_invalid_depth_and_nan_count() -> None:
    lc, _ = generate_synthetic_box(n_nan_points=5, seed=11)
    bad_res = PipelineResult(
        target_id=lc.target_id,
        period=3.5,
        epoch=1.0,
        depth=1.5,
        detection_flag=True,
        n_dropped_nonfinite=0,
    )
    chk = run_unit_checks(bad_res, lc)
    assert chk.passed is False
    assert len(chk.details["failures"]) >= 2


def test_gate_g_validates_reference_and_rejects_faulty_candidate() -> None:
    ref_cfg = ReferenceConfig(
        min_period_days=1.0,
        max_period_days=10.0,
        n_periods=1000,
        detection_snr_threshold=7.0,
    )
    synth_cfg = SyntheticBoxConfig(period_days=3.5, depth=0.01, in_transit_fraction_q=0.03)
    tol = ToleranceConfig(tau_period=0.02, tau_depth=0.20, alias_mode="strict")

    cal_lc, cal_spec = generate_synthetic_box(
        SyntheticBoxConfig(period_days=2.8, depth=0.012, in_transit_fraction_q=0.03),
        target_id="CAL-01",
        role="calibration",
    )
    ctrl_lc = make_shuffled_control(cal_lc, seed=77, target_id="CTRL-01")
    ctrl_spec = TargetSpec(target_id="CTRL-01", role="control_shuffled")

    gate_ref = evaluate_gate_g(
        analyze_fn=lambda lc: run_reference_pipeline(lc, ref_cfg),
        unit_sample_curve=cal_lc,
        synth_config=synth_cfg,
        calibration_curves=[cal_lc],
        calibration_targets=[cal_spec],
        control_curves=[ctrl_lc],
        control_targets=[ctrl_spec],
        tolerances=tol,
        review=_accept_review(),
        reference_config=ref_cfg,
    )
    assert gate_ref.validated is True

    gate_bad = evaluate_gate_g(
        analyze_fn=lambda lc: FAULT_INJECTORS["depth_unit_scaling"](lc, ref_cfg),
        unit_sample_curve=cal_lc,
        synth_config=synth_cfg,
        calibration_curves=[cal_lc],
        calibration_targets=[cal_spec],
        control_curves=[ctrl_lc],
        control_targets=[ctrl_spec],
        tolerances=tol,
        review=_accept_review(),
        reference_config=ref_cfg,
    )
    assert gate_bad.validated is False
