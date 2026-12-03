"""Tests for offline protocol configuration, tolerances, and environment pin."""

from __future__ import annotations

from pathlib import Path

import pytest

from silent_errors_tess.config import (
    ProtocolConfig,
    TargetSpec,
    capture_environment_pin,
    freeze_tolerances_from_calibration,
    load_config,
    save_config,
)


def test_load_default_config_offline() -> None:
    cfg = load_config()
    assert cfg.status == "protocol_only_no_measurements"
    assert cfg.tolerances.tau_period is None
    assert cfg.tolerances.tau_depth is None
    assert cfg.tolerances.alias_factors == (0.5, 1.0, 2.0)
    assert cfg.targets == ()


def test_save_and_load_roundtrip(tmp_path: Path) -> None:
    target = TargetSpec(
        target_id="CAL-01",
        role="calibration",
        tic_id="TIC 123456",
        sector=1,
        period_days=3.2,
        depth=0.01,
    )
    cfg = ProtocolConfig(seed=7, targets=(target,))
    out = save_config(cfg, tmp_path / "cfg.json")
    loaded = load_config(out)
    assert loaded == cfg


def test_capture_environment_pin_offline() -> None:
    pin = capture_environment_pin(
        seed=99,
        network_disabled=True,
        timestamp_madrid="2026-11-28T19:00:00+01:00",
    )
    assert pin.seed == 99
    assert pin.network_disabled is True
    assert pin.timestamp_madrid == "2026-11-28T19:00:00+01:00"
    assert "numpy" in pin.packages
    assert "astropy" in pin.packages


def test_freeze_tolerances_from_calibration() -> None:
    tol = freeze_tolerances_from_calibration(
        period_residuals=[0.001, 0.005, 0.01, 0.02],
        depth_residuals=[0.05, 0.10, 0.15],
        quantile=0.75,
        alias_mode="harmonic_set",
    )
    assert tol.tau_period is not None
    assert tol.tau_depth is not None
    assert tol.calibration_quantile == 0.75
    assert tol.alias_mode == "harmonic_set"
    assert tol.tau_period == pytest.approx(0.0125)
    assert tol.tau_depth == pytest.approx(0.125)

    with pytest.raises(ValueError):
        freeze_tolerances_from_calibration([], None, 0.9)
    with pytest.raises(ValueError):
        freeze_tolerances_from_calibration([0.01], None, 0.0)
