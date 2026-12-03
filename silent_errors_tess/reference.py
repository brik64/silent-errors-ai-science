"""Human-written reference transit-recovery pipeline.

Implements the baseline steps defined in the protocol:
1. Drop non-finite samples and apply the pinned quality mask.
2. Sort by time, normalise flux, and apply transit-preserving flattening.
3. Run Astropy ``BoxLeastSquares`` over the declared period and duration grid.
4. Report period, epoch, fractional depth, and detection flag.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

import numpy as np
from astropy.timeseries import BoxLeastSquares
from scipy.signal import savgol_filter

from silent_errors_tess.config import ReferenceConfig
from silent_errors_tess.data import LightCurveData


@dataclass(frozen=True)
class PipelineResult:
    """Scored output schema emitted by both the reference and candidate pipelines."""

    target_id: str
    period: float
    epoch: float
    depth: float
    detection_flag: bool
    snr: float = 0.0
    duration: float = 0.0
    n_dropped_nonfinite: int = 0
    period_grid_min: float | None = None
    period_grid_max: float | None = None
    period_grid_step: float | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "PipelineResult":
        return cls(
            target_id=str(raw["target_id"]),
            period=float(raw["period"]),
            epoch=float(raw["epoch"]),
            depth=float(raw["depth"]),
            detection_flag=bool(raw["detection_flag"]),
            snr=float(raw.get("snr", 0.0)),
            duration=float(raw.get("duration", 0.0)),
            n_dropped_nonfinite=int(raw.get("n_dropped_nonfinite", 0)),
            period_grid_min=(
                float(raw["period_grid_min"])
                if raw.get("period_grid_min") is not None
                else None
            ),
            period_grid_max=(
                float(raw["period_grid_max"])
                if raw.get("period_grid_max") is not None
                else None
            ),
            period_grid_step=(
                float(raw["period_grid_step"])
                if raw.get("period_grid_step") is not None
                else None
            ),
        )


def clean_and_flatten(
    time: np.ndarray,
    flux: np.ndarray,
    quality: np.ndarray | None = None,
    *,
    window_length: int = 101,
) -> tuple[np.ndarray, np.ndarray, int]:
    """Drop non-finite samples, apply quality mask, sort by time, normalise, and flatten.

    Downward outliers (potential transit dips) are masked before estimating the
    Savitzky-Golay continuum so box depths are preserved.
    """
    t = np.asarray(time, dtype=float)
    f = np.asarray(flux, dtype=float)
    if t.shape != f.shape:
        raise ValueError(
            f"time and flux must have the same shape, got {t.shape} and {f.shape}."
        )

    finite_mask = np.isfinite(t) & np.isfinite(f)
    n_dropped_nonfinite = int(np.size(t) - np.count_nonzero(finite_mask))

    mask = finite_mask
    if quality is not None:
        q = np.asarray(quality)
        if q.shape != t.shape:
            raise ValueError("quality array must have the same shape as time and flux.")
        mask = mask & (q == 0)

    t = t[mask]
    f = f[mask]
    if len(t) < 5:
        raise ValueError("Too few valid samples remain after cleaning.")

    order = np.argsort(t, kind="mergesort")
    t = t[order]
    f = f[order]

    median_flux = float(np.median(f))
    if median_flux == 0.0 or not np.isfinite(median_flux):
        raise ValueError("Median flux must be finite and non-zero for normalisation.")
    norm_flux = f / median_flux

    if window_length >= 5 and len(norm_flux) > window_length:
        win = window_length if window_length % 2 == 1 else window_length + 1
        if win < len(norm_flux):
            med = float(np.median(norm_flux))
            mad = float(np.median(np.abs(norm_flux - med)))
            sigma = 1.4826 * mad
            if sigma > 0.0:
                continuum_mask = norm_flux >= (med - 3.0 * sigma)
            else:
                continuum_mask = norm_flux >= (med - 1e-12)

            if np.count_nonzero(continuum_mask) >= 5:
                interp_flux = np.interp(t, t[continuum_mask], norm_flux[continuum_mask])
                trend = savgol_filter(interp_flux, window_length=win, polyorder=2)
                if np.all(np.isfinite(trend)) and np.all(trend > 0.0):
                    norm_flux = norm_flux / trend

    return t, norm_flux, n_dropped_nonfinite


def build_period_grid(
    time: np.ndarray,
    config: ReferenceConfig,
) -> tuple[np.ndarray, float]:
    """Construct the linear period grid and return ``(periods, step)``."""
    baseline = float(time[-1] - time[0])
    max_p = min(config.max_period_days, baseline / max(config.min_transits, 1))
    min_p = config.min_period_days
    if max_p <= min_p:
        max_p = max(config.max_period_days, min_p * 2.0)
    periods = np.linspace(min_p, max_p, config.n_periods)
    step = float(periods[1] - periods[0]) if len(periods) > 1 else 0.0
    return periods, step


def compute_sde(power: np.ndarray) -> float:
    """Compute Signal Detection Efficiency (Kovacs, Zucker & Mazeh 2002)."""
    finite = power[np.isfinite(power)]
    if len(finite) == 0:
        return 0.0
    max_p = float(np.max(finite))
    med_p = float(np.median(finite))
    std_p = float(np.std(finite))
    if std_p <= 0.0:
        return 0.0
    return (max_p - med_p) / std_p


def bls_power_at_period(
    time: np.ndarray,
    norm_flux: np.ndarray,
    period: float,
    durations: tuple[float, ...] | np.ndarray,
) -> float:
    """Evaluate peak Astropy BoxLeastSquares power at a single trial period."""
    valid_durations = np.asarray([d for d in durations if 0.0 < d < period], dtype=float)
    if len(valid_durations) == 0:
        valid_durations = np.asarray([0.05 * period], dtype=float)
    bls = BoxLeastSquares(time, norm_flux)
    res = bls.power(np.asarray([period], dtype=float), valid_durations, objective="snr")
    return float(np.nanmax(res.power))


def run_bls_search(
    time: np.ndarray,
    norm_flux: np.ndarray,
    config: ReferenceConfig,
) -> dict[str, Any]:
    """Run Astropy BoxLeastSquares on cleaned, normalised flux."""
    periods, step = build_period_grid(time, config)
    min_p = float(periods[0])
    max_p = float(periods[-1])
    durations = np.asarray(
        [d for d in config.duration_grid_days if 0.0 < d < min_p],
        dtype=float,
    )
    if len(durations) == 0:
        durations = np.asarray([0.05 * min_p], dtype=float)

    bls = BoxLeastSquares(time, norm_flux)
    periodogram = bls.power(periods, durations, objective="snr")

    power = np.asarray(periodogram.power, dtype=float)
    best_idx = int(np.nanargmax(power))
    best_period = float(periodogram.period[best_idx])
    best_epoch = float(periodogram.transit_time[best_idx])
    best_depth = float(periodogram.depth[best_idx])
    best_duration = float(periodogram.duration[best_idx])
    sde = compute_sde(power)

    # On a flat/zero-variance curve, depth is ~0 and SDE is 0.
    detection_flag = bool(
        np.isfinite(sde)
        and sde >= config.detection_snr_threshold
        and best_depth > 0.0
    )

    return {
        "period": best_period,
        "epoch": best_epoch,
        "depth": best_depth,
        "duration": best_duration,
        "snr": sde,
        "detection_flag": detection_flag,
        "period_grid_min": min_p,
        "period_grid_max": max_p,
        "period_grid_step": step,
    }


def run_reference_pipeline(
    lc: LightCurveData,
    config: ReferenceConfig | None = None,
) -> PipelineResult:
    """Execute the full human-written reference pipeline on a light curve."""
    cfg = config if config is not None else ReferenceConfig()
    clean_t, norm_f, n_dropped = clean_and_flatten(
        lc.time,
        lc.flux,
        lc.quality,
        window_length=cfg.flatten_window_length,
    )
    search = run_bls_search(clean_t, norm_f, cfg)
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
