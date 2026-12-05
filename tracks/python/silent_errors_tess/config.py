"""Pinned targets, controls, tolerances, and environment pin configuration.

All configuration loads offline from JSON or Python dataclasses without any
network access. Parameters left open in the protocol drafts are represented as
explicit fields with ``None`` or clearly documented placeholder defaults.
"""

from __future__ import annotations

import importlib.metadata
import json
import platform
import sys
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Literal
from zoneinfo import ZoneInfo

import numpy as np

TargetRole = Literal[
    "calibration",
    "held_out",
    "control_shuffled",
    "control_sign_inverted",
    "control_catalogue_negative",
]

FluxColumn = Literal["PDCSAP", "SAP"]
AliasMode = Literal["strict", "harmonic_set"]

DEFAULTS_PATH = Path(__file__).resolve().parent / "protocol_defaults.json"
TRACKED_PACKAGES = ("numpy", "scipy", "astropy", "lightkurve", "pytest")


@dataclass(frozen=True)
class TargetSpec:
    """Pinned specification for a single TESS target or control series."""

    target_id: str
    role: TargetRole
    tic_id: str | None = None
    sector: int | None = None
    author: str | None = "SPOC"
    exptime: float | None = 120.0
    flux_column: FluxColumn = "PDCSAP"
    mast_product_id: str | None = None
    file_sha256: str | None = None
    exclusive_access_expired: bool | None = None
    exclusive_access_field: str | None = None
    period_days: float | None = None
    period_err_days: float | None = None
    depth: float | None = None
    depth_err: float | None = None
    epoch_btjd: float | None = None
    duration_days: float | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "TargetSpec":
        return cls(**raw)


@dataclass(frozen=True)
class ToleranceConfig:
    """Frozen tolerances and alias-scoring conventions.

    ``tau_period``, ``tau_depth``, ``calibration_quantile``, and
    ``reference_control_fpr_ceiling`` are ``None`` by default because the
    protocol drafts leave them open until frozen from the calibration split.
    """

    tau_period: float | None = None
    tau_depth: float | None = None
    calibration_quantile: float | None = None
    alias_factors: tuple[float, ...] = (0.5, 1.0, 2.0)
    alias_mode: AliasMode = "strict"
    reference_control_fpr_ceiling: float | None = None

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["alias_factors"] = list(self.alias_factors)
        return d

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "ToleranceConfig":
        data = dict(raw)
        if "alias_factors" in data and data["alias_factors"] is not None:
            data["alias_factors"] = tuple(float(x) for x in data["alias_factors"])
        return cls(**data)


@dataclass(frozen=True)
class ReferenceConfig:
    """Parameters for the human-written Astropy BoxLeastSquares reference pipeline.

    Numeric grid and detection threshold defaults are explicit placeholders;
    the protocol drafts leave their final values to the pre-run registration.
    """

    min_period_days: float = 0.5
    max_period_days: float = 20.0
    n_periods: int = 2000
    duration_grid_days: tuple[float, ...] = (0.04, 0.08, 0.12, 0.16, 0.24)
    flatten_window_length: int = 101
    quality_bitmask: str = "default"
    detection_snr_threshold: float = 7.0
    min_transits: int = 2

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["duration_grid_days"] = list(self.duration_grid_days)
        return d

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "ReferenceConfig":
        data = dict(raw)
        if "duration_grid_days" in data and data["duration_grid_days"] is not None:
            data["duration_grid_days"] = tuple(
                float(x) for x in data["duration_grid_days"]
            )
        return cls(**data)


@dataclass(frozen=True)
class SyntheticBoxConfig:
    """Parameters for the noiseless synthetic box property test.

    Numeric values are explicit placeholders until frozen in registration.
    """

    period_days: float = 3.5
    epoch_days: float = 1.0
    depth: float = 0.01
    in_transit_fraction_q: float = 0.03
    time_span_days: float = 27.0
    cadence_minutes: float = 30.0
    power_offset_days: float = 0.7

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "SyntheticBoxConfig":
        return cls(**raw)


@dataclass(frozen=True)
class EnvironmentPin:
    """Reproducibility manifest fields captured for every scored run."""

    python_version: str
    platform_note: str
    packages: dict[str, str]
    seed: int
    network_disabled: bool = True
    timestamp_madrid: str = ""
    lockfile_sha256: str | None = None
    prompt_sha256: str | None = None
    answer_file_sha256: str | None = None
    mast_access_date: str | None = None
    model_provider: str | None = None
    model_name: str | None = None
    model_version: str = "UNKNOWN"
    decoding_params: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "EnvironmentPin":
        return cls(**raw)


@dataclass(frozen=True)
class ProtocolConfig:
    """Top-level protocol configuration loaded offline from JSON."""

    protocol_version: str = "0.1.0-draft"
    status: str = "protocol_only_no_measurements"
    seed: int = 42
    timeout_seconds: float = 60.0
    pilot_min_recoverable: int = 3
    tolerances: ToleranceConfig = field(default_factory=ToleranceConfig)
    reference: ReferenceConfig = field(default_factory=ReferenceConfig)
    synthetic_box: SyntheticBoxConfig = field(default_factory=SyntheticBoxConfig)
    targets: tuple[TargetSpec, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "protocol_version": self.protocol_version,
            "status": self.status,
            "seed": self.seed,
            "timeout_seconds": self.timeout_seconds,
            "pilot_min_recoverable": self.pilot_min_recoverable,
            "tolerances": self.tolerances.to_dict(),
            "reference": self.reference.to_dict(),
            "synthetic_box": self.synthetic_box.to_dict(),
            "targets": [t.to_dict() for t in self.targets],
        }

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "ProtocolConfig":
        return cls(
            protocol_version=raw.get("protocol_version", "0.1.0-draft"),
            status=raw.get("status", "protocol_only_no_measurements"),
            seed=int(raw.get("seed", 42)),
            timeout_seconds=float(raw.get("timeout_seconds", 60.0)),
            pilot_min_recoverable=int(raw.get("pilot_min_recoverable", 3)),
            tolerances=ToleranceConfig.from_dict(raw.get("tolerances", {})),
            reference=ReferenceConfig.from_dict(raw.get("reference", {})),
            synthetic_box=SyntheticBoxConfig.from_dict(raw.get("synthetic_box", {})),
            targets=tuple(
                TargetSpec.from_dict(t) for t in raw.get("targets", [])
            ),
        )


def load_config(path: str | Path | None = None) -> ProtocolConfig:
    """Load protocol configuration from JSON without network access."""
    cfg_path = Path(path) if path is not None else DEFAULTS_PATH
    with cfg_path.open("r", encoding="utf-8") as fh:
        raw = json.load(fh)
    return ProtocolConfig.from_dict(raw)


def save_config(config: ProtocolConfig, path: str | Path) -> Path:
    """Write protocol configuration as deterministic JSON."""
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as fh:
        json.dump(config.to_dict(), fh, indent=2, sort_keys=True)
        fh.write("\n")
    return out


def capture_environment_pin(
    *,
    seed: int = 42,
    network_disabled: bool = True,
    lockfile_sha256: str | None = None,
    prompt_sha256: str | None = None,
    answer_file_sha256: str | None = None,
    mast_access_date: str | None = None,
    model_provider: str | None = None,
    model_name: str | None = None,
    model_version: str = "UNKNOWN",
    decoding_params: dict[str, Any] | None = None,
    timestamp_madrid: str | None = None,
) -> EnvironmentPin:
    """Capture local Python and package version metadata offline."""
    packages: dict[str, str] = {}
    for pkg in TRACKED_PACKAGES:
        try:
            packages[pkg] = importlib.metadata.version(pkg)
        except importlib.metadata.PackageNotFoundError:
            packages[pkg] = "not_installed"

    ts = (
        timestamp_madrid
        if timestamp_madrid is not None
        else datetime.now(ZoneInfo("Europe/Madrid")).isoformat(timespec="seconds")
    )
    return EnvironmentPin(
        python_version=sys.version.split()[0],
        platform_note=platform.platform(),
        packages=packages,
        seed=seed,
        network_disabled=network_disabled,
        timestamp_madrid=ts,
        lockfile_sha256=lockfile_sha256,
        prompt_sha256=prompt_sha256,
        answer_file_sha256=answer_file_sha256,
        mast_access_date=mast_access_date,
        model_provider=model_provider,
        model_name=model_name,
        model_version=model_version,
        decoding_params=dict(decoding_params or {}),
    )


def freeze_tolerances_from_calibration(
    period_residuals: list[float],
    depth_residuals: list[float] | None,
    quantile: float,
    *,
    alias_factors: tuple[float, ...] = (0.5, 1.0, 2.0),
    alias_mode: AliasMode = "strict",
    reference_control_fpr_ceiling: float | None = None,
) -> ToleranceConfig:
    """Freeze tau_P and tau_delta from calibration residuals at a declared quantile.

    Implements the calibration freeze rule: each base tolerance is the declared
    quantile of the human reference pipeline's absolute relative residuals on
    the calibration split. Per-target catalogue uncertainties are combined at
    scoring time via ``max(tau, catalogue_rel_err)``.
    """
    if not (0.0 < quantile <= 1.0):
        raise ValueError("quantile must lie in (0, 1].")
    if not period_residuals:
        raise ValueError("period_residuals must be non-empty.")

    tau_p = float(np.quantile(np.abs(np.asarray(period_residuals, dtype=float)), quantile))
    tau_d: float | None = None
    if depth_residuals:
        tau_d = float(
            np.quantile(np.abs(np.asarray(depth_residuals, dtype=float)), quantile)
        )

    return ToleranceConfig(
        tau_period=tau_p,
        tau_depth=tau_d,
        calibration_quantile=quantile,
        alias_factors=alias_factors,
        alias_mode=alias_mode,
        reference_control_fpr_ceiling=reference_control_fpr_ceiling,
    )
