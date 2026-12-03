"""Tests for synthetic box generator and controlled silent-error injectors."""

from __future__ import annotations

from pathlib import Path

from silent_errors_tess.config import ReferenceConfig, SyntheticBoxConfig, ToleranceConfig
from silent_errors_tess.data import make_shuffled_control
from silent_errors_tess.injection import (
    FAULT_INJECTORS,
    generate_synthetic_box,
    write_candidate_script,
)
from silent_errors_tess.scoring import OutcomeBin, score_run


def test_all_fault_injectors_trigger_expected_silent_errors() -> None:
    synth_cfg = SyntheticBoxConfig(
        period_days=3.5,
        epoch_days=1.0,
        depth=0.01,
        in_transit_fraction_q=0.03,
        time_span_days=27.0,
        cadence_minutes=30.0,
    )
    ref_cfg = ReferenceConfig(
        min_period_days=1.0,
        max_period_days=10.0,
        n_periods=1000,
        detection_snr_threshold=7.0,
    )
    tol = ToleranceConfig(tau_period=0.02, tau_depth=0.20, alias_mode="strict")

    lc, truth = generate_synthetic_box(synth_cfg, target_id="INJ-01", role="held_out")
    assert score_run(truth, FAULT_INJECTORS["reference"](lc, ref_cfg), tol).outcome == OutcomeBin.PASS

    # Depth and period silent errors on clean box
    for fault in (
        "detrend_window_off_by_one",
        "depth_unit_scaling",
        "period_alias_double",
        "period_alias_half",
        "time_sort_bug",
        "detection_threshold_always_false",
        "hardcoded_period",
    ):
        res = FAULT_INJECTORS[fault](lc, ref_cfg)
        sc = score_run(truth, res, tol)
        assert sc.outcome == OutcomeBin.SILENT_ERROR, f"{fault} unexpectedly passed"

    # Unnormalised flux silent error on scaled flux (raw counts ~10000)
    lc_scaled, truth_scaled = generate_synthetic_box(
        synth_cfg, target_id="INJ-SCALED", role="held_out", flux_scale=10000.0
    )
    sc_unnorm = score_run(
        truth_scaled, FAULT_INJECTORS["unnormalised_flux"](lc_scaled, ref_cfg), tol
    )
    assert sc_unnorm.outcome == OutcomeBin.SILENT_ERROR
    assert sc_unnorm.depth_silent_error is True

    # NaN handling bug on curve containing NaNs
    lc_nan, truth_nan = generate_synthetic_box(
        synth_cfg, target_id="INJ-NAN", role="held_out", n_nan_points=25, seed=9
    )
    sc_nan = score_run(
        truth_nan, FAULT_INJECTORS["nan_handling_bug"](lc_nan, ref_cfg), tol
    )
    assert sc_nan.outcome == OutcomeBin.SILENT_ERROR

    # Detection threshold always true causes false positive on shuffled control
    ctrl_lc = make_shuffled_control(lc, seed=55, target_id="INJ-CTRL")
    ctrl_spec = truth.__class__(target_id="INJ-CTRL", role="control_shuffled")
    sc_fp = score_run(
        ctrl_spec,
        FAULT_INJECTORS["detection_threshold_always_true"](ctrl_lc, ref_cfg),
        tol,
    )
    assert sc_fp.outcome == OutcomeBin.SILENT_ERROR
    assert sc_fp.false_positive is True


def test_write_candidate_script(tmp_path: Path) -> None:
    script = write_candidate_script("period_alias_double", tmp_path / "cand.py")
    assert script.exists()
    assert "period_alias_double" in script.read_text(encoding="utf-8")
