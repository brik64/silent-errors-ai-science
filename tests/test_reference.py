"""Tests for the human-written reference BLS transit-recovery pipeline."""

from __future__ import annotations

import numpy as np

from silent_errors_tess.config import ReferenceConfig, SyntheticBoxConfig
from silent_errors_tess.data import make_shuffled_control
from silent_errors_tess.injection import generate_synthetic_box
from silent_errors_tess.reference import (
    bls_power_at_period,
    clean_and_flatten,
    run_reference_pipeline,
)


def test_clean_and_flatten_drops_nans_sorts_and_preserves_box_depth() -> None:
    synth_cfg = SyntheticBoxConfig(period_days=3.5, depth=0.01, in_transit_fraction_q=0.03)
    lc, _ = generate_synthetic_box(synth_cfg, n_nan_points=10, seed=5)
    # Scramble order to confirm sorting
    rev_time = lc.time[::-1]
    rev_flux = lc.flux[::-1]
    t, f, n_dropped = clean_and_flatten(rev_time, rev_flux, window_length=101)
    assert n_dropped == 10
    assert np.all(np.diff(t) > 0)
    assert np.isclose(np.median(f), 1.0, atol=1e-6)
    assert np.isclose(1.0 - np.min(f), 0.01, atol=1e-4)


def test_reference_recovers_noiseless_box_and_rejects_shuffled_control() -> None:
    synth_cfg = SyntheticBoxConfig(
        period_days=3.5,
        epoch_days=1.0,
        depth=0.01,
        in_transit_fraction_q=0.03,
        time_span_days=27.0,
        cadence_minutes=30.0,
    )
    lc, truth = generate_synthetic_box(synth_cfg, target_id="REF-BOX")
    ref_cfg = ReferenceConfig(
        min_period_days=1.0,
        max_period_days=10.0,
        n_periods=1000,
        detection_snr_threshold=7.0,
    )
    res = run_reference_pipeline(lc, ref_cfg)
    assert res.detection_flag is True
    assert truth.period_days is not None
    assert truth.depth is not None
    assert abs(res.period - truth.period_days) / truth.period_days < 0.01
    assert abs(res.depth - truth.depth) / truth.depth < 0.15

    # BLS power invariant at injected period vs offset period
    t, f, _ = clean_and_flatten(lc.time, lc.flux, window_length=0)
    p_inj = bls_power_at_period(t, f, truth.period_days, ref_cfg.duration_grid_days)
    p_off = bls_power_at_period(
        t, f, truth.period_days + synth_cfg.power_offset_days, ref_cfg.duration_grid_days
    )
    assert p_inj > p_off

    # Shuffled control should not trigger a detection
    ctrl = make_shuffled_control(lc, seed=101)
    ctrl_res = run_reference_pipeline(ctrl, ref_cfg)
    assert ctrl_res.detection_flag is False
