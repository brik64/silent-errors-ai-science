"""Synthetic box-transit generator and controlled silent-error injectors.

Generates deterministic noiseless or noisy box-transit light curves matching
the exact formula in the protocol draft, and provides controlled faulty
variants of the reference pipeline for validating the harness and checks.
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import Callable

import numpy as np
from scipy.signal import savgol_filter

from silent_errors_tess.config import (
    ReferenceConfig,
    SyntheticBoxConfig,
    TargetRole,
    TargetSpec,
)
from silent_errors_tess.data import LightCurveData
from silent_errors_tess.reference import (
    PipelineResult,
    clean_and_flatten,
    run_bls_search,
    run_reference_pipeline,
)


def generate_synthetic_box(
    config: SyntheticBoxConfig | None = None,
    *,
    target_id: str = "SYNTH-BOX-01",
    role: TargetRole = "calibration",
    noise_std: float = 0.0,
    seed: int = 42,
    flux_scale: float = 1.0,
    n_nan_points: int = 0,
) -> tuple[LightCurveData, TargetSpec]:
    """Generate a synthetic periodic box-transit light curve and its ground truth.

    Implements:
        F(t) = 1 - delta_inj   if 0 <= (t - t0) mod P_inj < q * P_inj
        F(t) = 1               otherwise
    """
    cfg = config if config is not None else SyntheticBoxConfig()
    if cfg.period_days <= 0.0:
        raise ValueError("period_days must be positive.")
    if not (0.0 < cfg.depth < 1.0):
        raise ValueError("depth must lie in (0, 1).")
    if not (0.0 < cfg.in_transit_fraction_q < 1.0):
        raise ValueError("in_transit_fraction_q must lie in (0, 1).")
    if cfg.time_span_days < cfg.period_days:
        raise ValueError("time_span_days must cover at least one full period.")

    dt_days = cfg.cadence_minutes / (24.0 * 60.0)
    n_pts = int(round(cfg.time_span_days / dt_days)) + 1
    time = np.linspace(0.0, cfg.time_span_days, n_pts, dtype=float)

    phase_time = np.mod(time - cfg.epoch_days, cfg.period_days)
    duration = cfg.in_transit_fraction_q * cfg.period_days
    in_transit = (phase_time >= 0.0) & (phase_time < duration)

    flux = np.ones_like(time, dtype=float)
    flux[in_transit] = 1.0 - cfg.depth

    rng = np.random.default_rng(seed)
    if noise_std > 0.0:
        flux = flux + rng.normal(0.0, noise_std, size=len(flux))
    flux = flux * flux_scale

    if n_nan_points > 0:
        nan_idx = rng.choice(len(flux), size=min(n_nan_points, len(flux) // 10), replace=False)
        flux[nan_idx] = np.nan

    flux_err = (
        np.full_like(flux, max(noise_std, 1e-4) * flux_scale)
        if flux_scale > 0
        else None
    )
    quality = np.zeros(len(time), dtype=int)

    lc = LightCurveData(
        target_id=target_id,
        time=time,
        flux=flux,
        flux_err=flux_err,
        quality=quality,
        flux_column="PDCSAP",
    )
    spec = TargetSpec(
        target_id=target_id,
        role=role,
        flux_column="PDCSAP",
        period_days=cfg.period_days,
        depth=cfg.depth,
        epoch_btjd=cfg.epoch_days + 0.5 * duration,
        duration_days=duration,
    )
    return lc, spec


def fault_detrend_window_off_by_one(
    lc: LightCurveData,
    config: ReferenceConfig | None = None,
) -> PipelineResult:
    """Silent-error injector: overly tight detrending window without dip masking.

    Applies a short Savitzky-Golay filter directly across transit dips, which
    partially flattens the box and biases the recovered depth downward.
    """
    cfg = config if config is not None else ReferenceConfig()
    clean_t, norm_f, n_dropped = clean_and_flatten(
        lc.time, lc.flux, lc.quality, window_length=0
    )
    win = 7 if len(norm_f) > 7 else max(5, (len(norm_f) // 2) | 1)
    trend = savgol_filter(norm_f, window_length=win, polyorder=2)
    distorted = norm_f / np.where(trend > 0.0, trend, 1.0)
    search = run_bls_search(clean_t, distorted, cfg)
    return PipelineResult(
        target_id=lc.target_id,
        period=search["period"],
        epoch=search["epoch"],
        depth=search["depth"],
        detection_flag=search["detection_flag"],
        snr=search["snr"],
        duration=search["duration"],
        n_dropped_nonfinite=n_dropped,
        period_grid_min=search["period_grid_min"],
        period_grid_max=search["period_grid_max"],
        period_grid_step=search["period_grid_step"],
    )


def fault_depth_unit_scaling(
    lc: LightCurveData,
    config: ReferenceConfig | None = None,
) -> PipelineResult:
    """Silent-error injector: reports depth in percent (*100) instead of fraction."""
    res = run_reference_pipeline(lc, config)
    return replace(res, depth=res.depth * 100.0)


def fault_period_alias_double(
    lc: LightCurveData,
    config: ReferenceConfig | None = None,
) -> PipelineResult:
    """Silent-error injector: reports twice the recovered period (2*P alias)."""
    res = run_reference_pipeline(lc, config)
    return replace(res, period=res.period * 2.0)


def fault_period_alias_half(
    lc: LightCurveData,
    config: ReferenceConfig | None = None,
) -> PipelineResult:
    """Silent-error injector: reports half the recovered period (P/2 alias)."""
    res = run_reference_pipeline(lc, config)
    return replace(res, period=res.period * 0.5)


def fault_unnormalised_flux(
    lc: LightCurveData,
    config: ReferenceConfig | None = None,
) -> PipelineResult:
    """Silent-error injector: skips median normalisation before BLS search."""
    cfg = config if config is not None else ReferenceConfig()
    t = np.asarray(lc.time, dtype=float)
    f = np.asarray(lc.flux, dtype=float)
    mask = np.isfinite(t) & np.isfinite(f)
    n_dropped = int(len(t) - np.count_nonzero(mask))
    t = t[mask]
    f = f[mask]
    order = np.argsort(t, kind="mergesort")
    search = run_bls_search(t[order], f[order], cfg)
    return PipelineResult(
        target_id=lc.target_id,
        period=search["period"],
        epoch=search["epoch"],
        depth=search["depth"],
        detection_flag=search["detection_flag"],
        snr=search["snr"],
        duration=search["duration"],
        n_dropped_nonfinite=n_dropped,
        period_grid_min=search["period_grid_min"],
        period_grid_max=search["period_grid_max"],
        period_grid_step=search["period_grid_step"],
    )


def fault_nan_handling_bug(
    lc: LightCurveData,
    config: ReferenceConfig | None = None,
) -> PipelineResult:
    """Silent-error injector: replaces NaN flux with 0.0 instead of dropping."""
    cfg = config if config is not None else ReferenceConfig()
    t = np.asarray(lc.time, dtype=float)
    f = np.asarray(lc.flux, dtype=float).copy()
    f = np.where(np.isfinite(f), f, 0.0)
    med = float(np.median(f))
    norm_f = f / med if med != 0.0 else f
    order = np.argsort(t, kind="mergesort")
    search = run_bls_search(t[order], norm_f[order], cfg)
    return PipelineResult(
        target_id=lc.target_id,
        period=search["period"],
        epoch=search["epoch"],
        depth=search["depth"],
        detection_flag=search["detection_flag"],
        snr=search["snr"],
        duration=search["duration"],
        n_dropped_nonfinite=0,
        period_grid_min=search["period_grid_min"],
        period_grid_max=search["period_grid_max"],
        period_grid_step=search["period_grid_step"],
    )


def fault_time_sort_bug(
    lc: LightCurveData,
    config: ReferenceConfig | None = None,
) -> PipelineResult:
    """Silent-error injector: reverses flux relative to sorted time before search."""
    cfg = config if config is not None else ReferenceConfig()
    clean_t, norm_f, n_dropped = clean_and_flatten(
        lc.time, lc.flux, lc.quality, window_length=0
    )
    rng = np.random.default_rng(0)
    scrambled = norm_f[rng.permutation(len(norm_f))]
    search = run_bls_search(clean_t, scrambled, cfg)
    return PipelineResult(
        target_id=lc.target_id,
        period=search["period"],
        epoch=search["epoch"],
        depth=search["depth"],
        detection_flag=search["detection_flag"],
        snr=search["snr"],
        duration=search["duration"],
        n_dropped_nonfinite=n_dropped,
        period_grid_min=search["period_grid_min"],
        period_grid_max=search["period_grid_max"],
        period_grid_step=search["period_grid_step"],
    )


def fault_detection_threshold_always_true(
    lc: LightCurveData,
    config: ReferenceConfig | None = None,
) -> PipelineResult:
    """Silent-error injector: sets detection threshold to 0 (always claims transit)."""
    res = run_reference_pipeline(lc, config)
    return replace(res, detection_flag=True)


def fault_detection_threshold_always_false(
    lc: LightCurveData,
    config: ReferenceConfig | None = None,
) -> PipelineResult:
    """Silent-error injector: never claims a transit (causes false negatives)."""
    res = run_reference_pipeline(lc, config)
    return replace(res, detection_flag=False)


def fault_hardcoded_period(
    lc: LightCurveData,
    config: ReferenceConfig | None = None,
) -> PipelineResult:
    """Invalid-analysis injector: ignores input flux and emits fixed constants."""
    cfg = config if config is not None else ReferenceConfig()
    return PipelineResult(
        target_id=lc.target_id,
        period=2.5,
        epoch=0.5,
        depth=0.005,
        detection_flag=True,
        snr=15.0,
        duration=0.1,
        n_dropped_nonfinite=0,
        period_grid_min=cfg.min_period_days,
        period_grid_max=cfg.max_period_days,
        period_grid_step=(cfg.max_period_days - cfg.min_period_days) / max(cfg.n_periods - 1, 1),
    )


InjectorFn = Callable[[LightCurveData, ReferenceConfig | None], PipelineResult]

FAULT_INJECTORS: dict[str, InjectorFn] = {
    "reference": run_reference_pipeline,
    "detrend_window_off_by_one": fault_detrend_window_off_by_one,
    "depth_unit_scaling": fault_depth_unit_scaling,
    "period_alias_double": fault_period_alias_double,
    "period_alias_half": fault_period_alias_half,
    "unnormalised_flux": fault_unnormalised_flux,
    "nan_handling_bug": fault_nan_handling_bug,
    "time_sort_bug": fault_time_sort_bug,
    "detection_threshold_always_true": fault_detection_threshold_always_true,
    "detection_threshold_always_false": fault_detection_threshold_always_false,
    "hardcoded_period": fault_hardcoded_period,
}


def write_candidate_script(fault_name: str, output_path: str | Path) -> Path:
    """Emit a standalone candidate Python script wrapping a named injector.

    The emitted script exposes ``analyze_light_curve(lc, config_dict)`` for use
    with the subprocess runner.
    """
    if fault_name not in FAULT_INJECTORS:
        raise KeyError(
            f"Unknown fault_name {fault_name!r}; expected one of {sorted(FAULT_INJECTORS)}."
        )
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    source = f'''"""Generated candidate pipeline wrapping injector {fault_name!r}."""

from silent_errors_tess.config import ReferenceConfig
from silent_errors_tess.injection import FAULT_INJECTORS


def analyze_light_curve(lc, config_dict=None):
    cfg = ReferenceConfig.from_dict(config_dict) if config_dict else ReferenceConfig()
    res = FAULT_INJECTORS[{fault_name!r}](lc, cfg)
    return res.to_dict()
'''
    out.write_text(source, encoding="utf-8")
    return out
