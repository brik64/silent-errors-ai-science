"""Tests for outcome taxonomy, alias rule, tolerances, recoverable set, and metrics."""

from __future__ import annotations

import pytest

from silent_errors_tess.config import TargetSpec, ToleranceConfig
from silent_errors_tess.reference import PipelineResult
from silent_errors_tess.scoring import (
    OutcomeBin,
    clopper_pearson_interval,
    compute_rerun_agreement,
    compute_study_metrics,
    evaluate_period_error,
    identify_recoverable_set,
    score_run,
)


def test_alias_rule_strict_vs_harmonic_set() -> None:
    tol_strict = ToleranceConfig(tau_period=0.01, alias_mode="strict")
    tol_harm = ToleranceConfig(tau_period=0.01, alias_mode="harmonic_set")

    # 2 * P alias
    ev_strict = evaluate_period_error(7.0, 3.5, tol_strict)
    assert ev_strict.period_pass_strict is False
    assert ev_strict.period_pass_alias is True
    assert ev_strict.period_pass_primary is False
    assert ev_strict.alias_factor_used == 0.5
    assert ev_strict.is_harmonic_alias is True

    ev_harm = evaluate_period_error(7.0, 3.5, tol_harm)
    assert ev_harm.period_pass_primary is True
    assert ev_harm.alias_factor_used == 0.5

    # Catalogue uncertainty widens effective tolerance
    ev_unc = evaluate_period_error(3.6, 3.5, tol_strict, truth_period_err=0.2)
    assert ev_unc.effective_tau_period == pytest.approx(0.2 / 3.5)
    assert ev_unc.period_pass_primary is True


def test_outcome_bins_and_control_scoring() -> None:
    tol = ToleranceConfig(tau_period=0.02, tau_depth=0.2)
    planet = TargetSpec(target_id="P1", role="held_out", period_days=4.0, depth=0.01)
    control = TargetSpec(target_id="C1", role="control_shuffled")

    good = PipelineResult("P1", period=4.01, epoch=1.0, depth=0.0105, detection_flag=True)
    assert score_run(planet, good, tol).outcome == OutcomeBin.PASS

    wrong_p = PipelineResult("P1", period=6.0, epoch=1.0, depth=0.01, detection_flag=True)
    sc_wp = score_run(planet, wrong_p, tol)
    assert sc_wp.outcome == OutcomeBin.SILENT_ERROR
    assert sc_wp.period_silent_error is True

    fn = PipelineResult("P1", period=4.0, epoch=1.0, depth=0.01, detection_flag=False)
    sc_fn = score_run(planet, fn, tol)
    assert sc_fn.outcome == OutcomeBin.SILENT_ERROR
    assert sc_fn.false_negative is True

    fp_ctrl = PipelineResult("C1", period=2.0, epoch=0.5, depth=0.005, detection_flag=True)
    sc_fp = score_run(control, fp_ctrl, tol)
    assert sc_fp.outcome == OutcomeBin.SILENT_ERROR
    assert sc_fp.false_positive is True

    # Non-complete and invalid-analysis bins excluded from silent_error_indicator
    for bin_val in (
        OutcomeBin.RUN_FAILURE,
        OutcomeBin.TIMEOUT,
        OutcomeBin.INCOMPLETE_OUTPUT,
        OutcomeBin.INVALID_ANALYSIS,
    ):
        sc = score_run(planet, None, tol, outcome_override=bin_val)
        assert sc.outcome == bin_val
        assert sc.silent_error_indicator is None


def test_recoverable_set_and_study_metrics() -> None:
    tol = ToleranceConfig(tau_period=0.02, tau_depth=0.2)
    t1 = TargetSpec(target_id="H1", role="held_out", period_days=3.0, depth=0.01)
    t2 = TargetSpec(target_id="H2", role="held_out", period_days=5.0, depth=0.01)
    ctrl = TargetSpec(target_id="C1", role="control_shuffled")

    ref_s1 = score_run(t1, PipelineResult("H1", 3.0, 0.5, 0.01, True), tol)
    ref_s2 = score_run(t2, PipelineResult("H2", 9.0, 0.5, 0.01, True), tol)
    rec, lim = identify_recoverable_set([t1, t2], [ref_s1, ref_s2])
    assert rec == ["H1"]
    assert lim == ["H2"]

    # Candidate 1 passes gate and recovers H1; Candidate 2 fails gate and has silent error on H1
    s_good = score_run(t1, PipelineResult("H1", 3.01, 0.5, 0.01, True), tol)
    s_bad = score_run(t1, PipelineResult("H1", 6.0, 0.5, 0.01, True), tol)
    s_ctrl_ok = score_run(ctrl, PipelineResult("C1", 2.0, 0.5, 0.001, False), tol)
    s_ctrl_fp = score_run(ctrl, PipelineResult("C1", 2.0, 0.5, 0.005, True), tol)

    metrics = compute_study_metrics(
        [
            ("cand_good", s_good, True),
            ("cand_good", s_ctrl_ok, True),
            ("cand_bad", s_bad, False),
            ("cand_bad", s_ctrl_fp, False),
        ],
        recoverable_ids={"H1"},
    )
    assert metrics["silent_error_rate_unreviewed"]["rate"] == pytest.approx(0.5)
    assert metrics["silent_error_rate_checked"]["rate"] == pytest.approx(0.0)
    assert metrics["primary_contrast_delta_r"] == pytest.approx(0.5)
    assert metrics["withheld_fraction"]["rate"] == pytest.approx(0.5)
    assert metrics["checked_sensitivity_withheld_as_fail"]["rate"] == pytest.approx(0.5)
    assert metrics["gate_sensitivity"]["rate"] == pytest.approx(1.0)
    assert metrics["gate_false_rejection"]["rate"] == pytest.approx(0.0)
    assert metrics["control_shuffled_fpr"]["unreviewed"]["rate"] == pytest.approx(0.5)
    assert metrics["control_shuffled_fpr"]["checked"]["rate"] == pytest.approx(0.0)

    # Zero denominator returns None, never 0.0
    empty = compute_study_metrics([])
    assert empty["silent_error_rate_unreviewed"]["rate"] is None
    assert empty["primary_contrast_delta_r"] is None


def test_rerun_agreement_and_clopper_pearson() -> None:
    tol = ToleranceConfig(tau_period=0.02, tau_depth=0.1)
    r1 = PipelineResult("H1", 3.0, 0.5, 0.01, True)
    r2 = PipelineResult("H1", 3.005, 0.5, 0.0102, True)
    agree = compute_rerun_agreement([(r1, "aaa"), (r1, "bbb")], [(r1, "aaa"), (r2, "ccc")], tol)
    assert agree["practical_agreement"].rate == pytest.approx(1.0)
    assert agree["bit_for_bit_agreement"].rate == pytest.approx(0.5)

    lo, hi = clopper_pearson_interval(5, 10)
    assert lo is not None and hi is not None
    assert 0.0 < lo < 0.5 < hi < 1.0
    assert clopper_pearson_interval(0, 0) == (None, None)
