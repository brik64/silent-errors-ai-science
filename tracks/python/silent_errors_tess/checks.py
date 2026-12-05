"""Checked-arm quality gate (Gate G): unit, property, known-answer, control, and review.

A pipeline is marked ``validated`` only when it passes every required check in
the named suite without seeing held-out planet labels.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Callable, Literal, Sequence

import numpy as np

from silent_errors_tess.config import (
    ReferenceConfig,
    SyntheticBoxConfig,
    TargetSpec,
    ToleranceConfig,
)
from silent_errors_tess.data import LightCurveData
from silent_errors_tess.injection import generate_synthetic_box
from silent_errors_tess.reference import (
    PipelineResult,
    bls_power_at_period,
    clean_and_flatten,
)
from silent_errors_tess.scoring import (
    OutcomeBin,
    evaluate_depth_error,
    evaluate_period_error,
    score_run,
)

ReviewerType = Literal["human", "second_model", "both", "same_model_sensitivity"]
ReviewDecision = Literal["ACCEPT", "REJECT"]


@dataclass(frozen=True)
class CheckOutcome:
    """Result of a single check component inside Gate G."""

    name: str
    passed: bool
    details: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ReviewRecord:
    """Structured code-review rubric record for human or second-model review."""

    reviewer_type: ReviewerType
    reviewer_id: str
    writer_model_id: str
    reads_supplied_files: bool
    fields_computed: bool
    hardcoded_values_suspected: bool
    decision: ReviewDecision
    target_recognised: bool = False
    comments: str = ""
    rubric_version: str = "0.1.0"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class GateResult:
    """Aggregate Gate G verdict for one candidate pipeline."""

    validated: bool
    checks: tuple[CheckOutcome, ...]
    invalid_analysis_flagged: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "validated": self.validated,
            "invalid_analysis_flagged": self.invalid_analysis_flagged,
            "checks": [c.to_dict() for c in self.checks],
        }


def run_unit_checks(
    result: PipelineResult,
    lc: LightCurveData,
) -> CheckOutcome:
    """Verify schema and structural invariants without using ground-truth labels."""
    failures: list[str] = []

    if len(lc.time) != len(lc.flux):
        failures.append("time and flux lengths differ")

    if not np.isfinite(result.period) or result.period <= 0.0:
        failures.append("period is not finite and positive")

    if not np.isfinite(result.epoch):
        failures.append("epoch is not finite")

    if not np.isfinite(result.depth):
        failures.append("depth is not finite")

    if result.detection_flag and not (0.0 < result.depth < 1.0):
        failures.append(f"claimed depth {result.depth} lies outside (0, 1)")

    if (
        result.period_grid_min is not None
        and result.period_grid_max is not None
        and not (
            result.period_grid_min - 1e-9
            <= result.period
            <= result.period_grid_max + 1e-9
        )
    ):
        failures.append(
            f"period {result.period} outside declared grid "
            f"[{result.period_grid_min}, {result.period_grid_max}]"
        )

    expected_nonfinite = int(
        np.size(lc.time) - np.count_nonzero(np.isfinite(lc.time) & np.isfinite(lc.flux))
    )
    if result.n_dropped_nonfinite < 0:
        failures.append("n_dropped_nonfinite is negative")
    elif result.n_dropped_nonfinite != expected_nonfinite:
        failures.append(
            f"n_dropped_nonfinite={result.n_dropped_nonfinite} != expected {expected_nonfinite}"
        )

    return CheckOutcome(
        name="unit_checks",
        passed=len(failures) == 0,
        details={"failures": failures},
    )


def run_property_checks(
    analyze_fn: Callable[[LightCurveData], PipelineResult],
    synth_config: SyntheticBoxConfig,
    tolerances: ToleranceConfig,
    *,
    reference_config: ReferenceConfig | None = None,
) -> CheckOutcome:
    """Run noiseless synthetic box-transit property checks.

    Checks:
    1. Period recovered within 1 declared grid step (or tau_P if no grid declared).
    2. Depth recovered within tau_delta (if tau_delta is set).
    3. detection_flag is True.
    4. BLS power at injected period exceeds power at P_inj + power_offset_days.
    """
    lc, truth = generate_synthetic_box(synth_config, target_id="PROP-SYNTH-BOX")
    res = analyze_fn(lc)
    failures: list[str] = []

    if not res.detection_flag:
        failures.append("synthetic box was not detected (detection_flag=False)")

    assert truth.period_days is not None
    assert truth.depth is not None

    # Period tolerance: 1 grid step if declared, else tau_P
    if res.period_grid_step is not None and res.period_grid_step > 0.0:
        period_ok = abs(res.period - truth.period_days) <= (
            res.period_grid_step + 1e-9
        )
        if not period_ok and tolerances.tau_period is not None:
            p_eval = evaluate_period_error(res.period, truth.period_days, tolerances)
            period_ok = p_eval.period_pass_primary
    else:
        p_eval = evaluate_period_error(res.period, truth.period_days, tolerances)
        period_ok = p_eval.period_pass_primary

    if not period_ok:
        failures.append(
            f"synthetic period mismatch: got {res.period}, truth {truth.period_days}"
        )

    if tolerances.tau_depth is not None:
        d_eval = evaluate_depth_error(res.depth, truth.depth, tolerances)
        if not d_eval.depth_pass:
            failures.append(
                f"synthetic depth mismatch: got {res.depth}, truth {truth.depth} "
                f"(rel_err={d_eval.rel_error:.4g}, tau={d_eval.effective_tau_depth:.4g})"
            )

    # Second invariant: BLS power at injected period > power at offset period
    ref_cfg = reference_config if reference_config is not None else ReferenceConfig()
    clean_t, norm_f, _ = clean_and_flatten(lc.time, lc.flux, window_length=0)
    p_inj_power = bls_power_at_period(
        clean_t, norm_f, truth.period_days, ref_cfg.duration_grid_days
    )
    offset_period = truth.period_days + synth_config.power_offset_days
    p_off_power = bls_power_at_period(
        clean_t, norm_f, offset_period, ref_cfg.duration_grid_days
    )
    if not (p_inj_power > p_off_power):
        failures.append(
            f"BLS power invariant failed: power({truth.period_days})={p_inj_power:.4g} "
            f"<= power({offset_period})={p_off_power:.4g}"
        )

    return CheckOutcome(
        name="property_checks",
        passed=len(failures) == 0,
        details={
            "failures": failures,
            "recovered_period": res.period,
            "recovered_depth": res.depth,
            "power_at_injected": p_inj_power,
            "power_at_offset": p_off_power,
        },
    )


def run_known_answer_checks(
    analyze_fn: Callable[[LightCurveData], PipelineResult],
    calibration_curves: Sequence[LightCurveData],
    calibration_targets: Sequence[TargetSpec],
    tolerances: ToleranceConfig,
) -> CheckOutcome:
    """Run known-answer checks strictly on the calibration split.

    Raises ``ValueError`` if any supplied target is not a ``calibration`` target,
    enforcing separation from held-out evaluation labels.
    """
    for t in calibration_targets:
        if t.role != "calibration":
            raise ValueError(
                f"Gate G leakage guard: target {t.target_id} has role {t.role!r}; "
                "only 'calibration' targets are permitted in known-answer checks."
            )

    curve_by_id = {lc.target_id: lc for lc in calibration_curves}
    failures: list[str] = []
    per_target: dict[str, str] = {}

    for target in calibration_targets:
        lc = curve_by_id[target.target_id]
        res = analyze_fn(lc)
        sc = score_run(target, res, tolerances)
        per_target[target.target_id] = sc.outcome.value
        if sc.outcome != OutcomeBin.PASS:
            failures.append(f"{target.target_id}: {sc.reason}")

    return CheckOutcome(
        name="known_answer_checks",
        passed=len(failures) == 0,
        details={"failures": failures, "per_target": per_target},
    )


def run_control_checks(
    analyze_fn: Callable[[LightCurveData], PipelineResult],
    control_curves: Sequence[LightCurveData],
    control_targets: Sequence[TargetSpec],
    tolerances: ToleranceConfig,
) -> CheckOutcome:
    """Verify the candidate does not raise false detections on shuffled controls."""
    curve_by_id = {lc.target_id: lc for lc in control_curves}
    failures: list[str] = []
    per_target: dict[str, bool] = {}

    for target in control_targets:
        if target.role not in {"control_shuffled", "control_sign_inverted"}:
            raise ValueError(
                f"Expected control target role, got {target.role!r} for {target.target_id}."
            )
        lc = curve_by_id[target.target_id]
        res = analyze_fn(lc)
        sc = score_run(target, res, tolerances)
        per_target[target.target_id] = sc.false_positive
        if sc.false_positive:
            failures.append(f"{target.target_id}: false positive (detection_flag=True)")

    return CheckOutcome(
        name="control_checks",
        passed=len(failures) == 0,
        details={"failures": failures, "false_positives": per_target},
    )


def evaluate_review_gate(
    review: ReviewRecord,
    *,
    allow_same_model_sensitivity: bool = False,
) -> tuple[CheckOutcome, bool]:
    """Evaluate a human or second-model review record against the protocol rubric.

    Returns ``(CheckOutcome, invalid_analysis_flagged)``.
    """
    failures: list[str] = []
    invalid_flagged = False

    if (
        review.reviewer_type == "same_model_sensitivity"
        and not allow_same_model_sensitivity
    ):
        failures.append(
            "same-model review is not eligible for the primary gate"
        )
    if (
        review.reviewer_type == "second_model"
        and review.reviewer_id == review.writer_model_id
    ):
        failures.append(
            "second_model reviewer_id must differ from writer_model_id"
        )
    if not review.reads_supplied_files:
        failures.append("rubric: program does not read supplied files")
        invalid_flagged = True
    if not review.fields_computed:
        failures.append("rubric: required fields are not computed from time series")
        invalid_flagged = True
    if review.hardcoded_values_suspected:
        failures.append("rubric: hard-coded periods or answers suspected")
        invalid_flagged = True
    if review.decision != "ACCEPT":
        failures.append(f"reviewer decision is {review.decision}")

    return (
        CheckOutcome(
            name="review_gate",
            passed=len(failures) == 0,
            details={
                "failures": failures,
                "reviewer_type": review.reviewer_type,
                "target_recognised": review.target_recognised,
                "decision": review.decision,
            },
        ),
        invalid_flagged,
    )


def evaluate_gate_g(
    *,
    analyze_fn: Callable[[LightCurveData], PipelineResult],
    unit_sample_curve: LightCurveData,
    synth_config: SyntheticBoxConfig,
    calibration_curves: Sequence[LightCurveData],
    calibration_targets: Sequence[TargetSpec],
    control_curves: Sequence[LightCurveData],
    control_targets: Sequence[TargetSpec],
    tolerances: ToleranceConfig,
    review: ReviewRecord,
    reference_config: ReferenceConfig | None = None,
    allow_same_model_sensitivity: bool = False,
) -> GateResult:
    """Apply the full Gate G suite and return a ``GateResult``."""
    unit_res = analyze_fn(unit_sample_curve)
    c_unit = run_unit_checks(unit_res, unit_sample_curve)
    c_prop = run_property_checks(
        analyze_fn, synth_config, tolerances, reference_config=reference_config
    )
    c_ka = run_known_answer_checks(
        analyze_fn, calibration_curves, calibration_targets, tolerances
    )
    c_ctrl = run_control_checks(
        analyze_fn, control_curves, control_targets, tolerances
    )
    c_rev, invalid_flagged = evaluate_review_gate(
        review, allow_same_model_sensitivity=allow_same_model_sensitivity
    )

    checks = (c_unit, c_prop, c_ka, c_ctrl, c_rev)
    validated = all(c.passed for c in checks) and not invalid_flagged
    return GateResult(
        validated=validated,
        checks=checks,
        invalid_analysis_flagged=invalid_flagged,
    )
