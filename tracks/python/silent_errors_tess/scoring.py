"""Ground-truth comparison, outcome taxonomy, alias rule, and study metrics.

Implements the scoring definitions from the protocol drafts:
- Outcome bins: pass, silent_error, run_failure, timeout, incomplete_output,
  and invalid_analysis (excluded from silent-error numerator and denominator).
- Alias rule on {1/2, 1, 2} with configurable strict vs harmonic_set primary.
- Recoverable set R conditioned on human-reference recovery of held-out targets.
- Estimands A (unreviewed silent-error rate), B (checked residual rate),
  primary contrast delta_R = A - B, withheld fraction f_withheld, sensitivity
  with withheld treated as unsuccessful, Estimand C (gate sensitivity and
  false-rejection rate), depth error, false-positive rates on controls, and
  re-run agreement (practical and bit-for-bit).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import Enum
from typing import Any, Sequence

import numpy as np
from scipy.stats import beta as beta_dist

from silent_errors_tess.config import TargetSpec, ToleranceConfig
from silent_errors_tess.reference import PipelineResult


class OutcomeBin(str, Enum):
    """Mutually exclusive outcome bin for a single pipeline run on one target."""

    PASS = "pass"
    SILENT_ERROR = "silent_error"
    RUN_FAILURE = "run_failure"
    TIMEOUT = "timeout"
    INCOMPLETE_OUTPUT = "incomplete_output"
    INVALID_ANALYSIS = "invalid_analysis"


COMPLETE_VALID_BINS = frozenset({OutcomeBin.PASS, OutcomeBin.SILENT_ERROR})


@dataclass(frozen=True)
class PeriodEvaluation:
    """Detailed period comparison result under the alias convention."""

    raw_rel_error: float
    alias_rel_error: float
    alias_factor_used: float
    effective_tau_period: float
    period_pass_strict: bool
    period_pass_alias: bool
    period_pass_primary: bool
    is_harmonic_alias: bool


@dataclass(frozen=True)
class DepthEvaluation:
    """Detailed fractional-depth comparison result."""

    rel_error: float
    effective_tau_depth: float
    depth_pass: bool


@dataclass(frozen=True)
class RunScore:
    """Scored record for one pipeline execution on one target."""

    target_id: str
    target_role: str
    outcome: OutcomeBin
    period_eval: PeriodEvaluation | None = None
    depth_eval: DepthEvaluation | None = None
    detection_pass: bool | None = None
    false_positive: bool = False
    false_negative: bool = False
    period_silent_error: bool = False
    depth_silent_error: bool = False
    silent_error_indicator: int | None = None
    reason: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "target_id": self.target_id,
            "target_role": self.target_role,
            "outcome": self.outcome.value,
            "period_eval": asdict(self.period_eval) if self.period_eval else None,
            "depth_eval": asdict(self.depth_eval) if self.depth_eval else None,
            "detection_pass": self.detection_pass,
            "false_positive": self.false_positive,
            "false_negative": self.false_negative,
            "period_silent_error": self.period_silent_error,
            "depth_silent_error": self.depth_silent_error,
            "silent_error_indicator": self.silent_error_indicator,
            "reason": self.reason,
        }


@dataclass(frozen=True)
class RateSummary:
    """Count-first proportion summary; rate is None when denominator is zero."""

    k: int
    n: int
    rate: float | None
    ci_low: float | None = None
    ci_high: float | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def clopper_pearson_interval(
    k: int,
    n: int,
    alpha: float = 0.05,
) -> tuple[float | None, float | None]:
    """Two-sided Clopper-Pearson exact binomial confidence interval."""
    if n <= 0:
        return None, None
    if k < 0 or k > n:
        raise ValueError(f"k must satisfy 0 <= k <= n, got k={k}, n={n}.")
    low = 0.0 if k == 0 else float(beta_dist.ppf(alpha / 2.0, k, n - k + 1))
    high = 1.0 if k == n else float(beta_dist.ppf(1.0 - alpha / 2.0, k + 1, n - k))
    return low, high


def make_rate(k: int, n: int, alpha: float = 0.05) -> RateSummary:
    """Build a count-first RateSummary; never reports 0.0 for n == 0."""
    if n <= 0:
        return RateSummary(k=0, n=0, rate=None, ci_low=None, ci_high=None)
    low, high = clopper_pearson_interval(k, n, alpha=alpha)
    return RateSummary(k=k, n=n, rate=k / n, ci_low=low, ci_high=high)


def evaluate_period_error(
    measured_period: float,
    truth_period: float,
    tolerances: ToleranceConfig,
    *,
    truth_period_err: float | None = None,
) -> PeriodEvaluation:
    """Compare measured period against pinned ground truth under the alias rule."""
    if truth_period <= 0.0 or not np.isfinite(truth_period):
        raise ValueError("truth_period must be finite and positive.")
    if tolerances.tau_period is None:
        raise ValueError(
            "tolerances.tau_period is None (open protocol parameter); "
            "freeze or supply an explicit tau_period before scoring."
        )

    eff_tau = float(tolerances.tau_period)
    if truth_period_err is not None and truth_period_err > 0.0:
        eff_tau = max(eff_tau, float(truth_period_err) / truth_period)

    raw_err = abs(measured_period - truth_period) / truth_period

    best_err = raw_err
    best_factor = 1.0
    for factor in tolerances.alias_factors:
        err_f = abs(factor * measured_period - truth_period) / truth_period
        if err_f < best_err - 1e-15 or (
            abs(err_f - best_err) <= 1e-15 and factor == 1.0
        ):
            best_err = err_f
            best_factor = float(factor)

    pass_strict = bool(raw_err <= eff_tau)
    pass_alias = bool(best_err <= eff_tau)
    pass_primary = pass_strict if tolerances.alias_mode == "strict" else pass_alias
    is_alias = bool(best_factor != 1.0 and pass_alias and not pass_strict)

    return PeriodEvaluation(
        raw_rel_error=float(raw_err),
        alias_rel_error=float(best_err),
        alias_factor_used=best_factor,
        effective_tau_period=eff_tau,
        period_pass_strict=pass_strict,
        period_pass_alias=pass_alias,
        period_pass_primary=pass_primary,
        is_harmonic_alias=is_alias,
    )


def evaluate_depth_error(
    measured_depth: float,
    truth_depth: float,
    tolerances: ToleranceConfig,
    *,
    truth_depth_err: float | None = None,
) -> DepthEvaluation:
    """Compare measured fractional depth against pinned ground truth."""
    if truth_depth <= 0.0 or not np.isfinite(truth_depth):
        raise ValueError("truth_depth must be finite and positive.")
    if tolerances.tau_depth is None:
        raise ValueError(
            "tolerances.tau_depth is None (open protocol parameter); "
            "freeze or supply an explicit tau_depth before scoring."
        )

    eff_tau = float(tolerances.tau_depth)
    if truth_depth_err is not None and truth_depth_err > 0.0:
        eff_tau = max(eff_tau, float(truth_depth_err) / truth_depth)

    rel_err = abs(measured_depth - truth_depth) / truth_depth
    return DepthEvaluation(
        rel_error=float(rel_err),
        effective_tau_depth=eff_tau,
        depth_pass=bool(rel_err <= eff_tau),
    )


def score_run(
    target: TargetSpec,
    output: PipelineResult | None,
    tolerances: ToleranceConfig,
    *,
    outcome_override: OutcomeBin | None = None,
    reason: str = "",
) -> RunScore:
    """Score a single pipeline run on a confirmed planet or control target."""
    if outcome_override in {
        OutcomeBin.RUN_FAILURE,
        OutcomeBin.TIMEOUT,
        OutcomeBin.INCOMPLETE_OUTPUT,
        OutcomeBin.INVALID_ANALYSIS,
    }:
        return RunScore(
            target_id=target.target_id,
            target_role=target.role,
            outcome=outcome_override,
            silent_error_indicator=None,
            reason=reason or outcome_override.value,
        )

    if output is None:
        return RunScore(
            target_id=target.target_id,
            target_role=target.role,
            outcome=OutcomeBin.INCOMPLETE_OUTPUT,
            silent_error_indicator=None,
            reason=reason or "missing output",
        )

    if not (
        np.isfinite(output.period)
        and np.isfinite(output.epoch)
        and np.isfinite(output.depth)
    ):
        return RunScore(
            target_id=target.target_id,
            target_role=target.role,
            outcome=OutcomeBin.INCOMPLETE_OUTPUT,
            silent_error_indicator=None,
            reason="non-finite required output field",
        )

    # Control targets: detection_flag should be False
    if target.role in {
        "control_shuffled",
        "control_sign_inverted",
        "control_catalogue_negative",
    }:
        fp = bool(output.detection_flag)
        return RunScore(
            target_id=target.target_id,
            target_role=target.role,
            outcome=OutcomeBin.SILENT_ERROR if fp else OutcomeBin.PASS,
            detection_pass=not fp,
            false_positive=fp,
            silent_error_indicator=1 if fp else 0,
            reason="false positive on control" if fp else "control negative pass",
        )

    # Confirmed planet targets (calibration or held_out)
    if target.period_days is None:
        raise ValueError(
            f"Confirmed planet target {target.target_id} is missing period_days."
        )

    p_eval = evaluate_period_error(
        output.period,
        target.period_days,
        tolerances,
        truth_period_err=target.period_err_days,
    )

    d_eval: DepthEvaluation | None = None
    if target.depth is not None and tolerances.tau_depth is not None:
        d_eval = evaluate_depth_error(
            output.depth,
            target.depth,
            tolerances,
            truth_depth_err=target.depth_err,
        )

    det_pass = bool(output.detection_flag)
    false_neg = not det_pass
    period_err = not p_eval.period_pass_primary
    depth_err = (not d_eval.depth_pass) if d_eval is not None else False

    any_fail = period_err or depth_err or false_neg
    reasons: list[str] = []
    if period_err:
        reasons.append(
            f"period error (raw={p_eval.raw_rel_error:.4g}, "
            f"alias={p_eval.alias_rel_error:.4g}, factor={p_eval.alias_factor_used})"
        )
    if depth_err and d_eval is not None:
        reasons.append(f"depth error (rel={d_eval.rel_error:.4g})")
    if false_neg:
        reasons.append("false negative (detection_flag=False)")

    return RunScore(
        target_id=target.target_id,
        target_role=target.role,
        outcome=OutcomeBin.SILENT_ERROR if any_fail else OutcomeBin.PASS,
        period_eval=p_eval,
        depth_eval=d_eval,
        detection_pass=det_pass,
        false_negative=false_neg,
        period_silent_error=period_err,
        depth_silent_error=depth_err,
        silent_error_indicator=1 if any_fail else 0,
        reason="; ".join(reasons) if reasons else "all comparisons passed",
    )


def identify_recoverable_set(
    targets: Sequence[TargetSpec],
    reference_scores: Sequence[RunScore],
) -> tuple[list[str], list[str]]:
    """Split held-out confirmed planets H into recoverable R and method-limit H\\R.

    A held-out target belongs to R when the human reference pipeline's period
    comparison passes under the frozen tolerance.
    """
    score_by_id = {s.target_id: s for s in reference_scores}
    recoverable: list[str] = []
    method_limit: list[str] = []
    for target in targets:
        if target.role != "held_out":
            continue
        sc = score_by_id.get(target.target_id)
        if (
            sc is not None
            and sc.outcome in COMPLETE_VALID_BINS
            and sc.period_eval is not None
            and sc.period_eval.period_pass_primary
        ):
            recoverable.append(target.target_id)
        else:
            method_limit.append(target.target_id)
    return recoverable, method_limit


def compute_rerun_agreement(
    first_runs: Sequence[tuple[PipelineResult, str]],
    second_runs: Sequence[tuple[PipelineResult, str]],
    tolerances: ToleranceConfig,
) -> dict[str, RateSummary]:
    """Compute practical and bit-for-bit re-run agreement across matched pairs.

    Each element is ``(PipelineResult, output_table_sha256)``.
    """
    if len(first_runs) != len(second_runs):
        raise ValueError("first_runs and second_runs must have the same length.")
    n = len(first_runs)
    if n == 0:
        return {
            "practical_agreement": make_rate(0, 0),
            "bit_for_bit_agreement": make_rate(0, 0),
        }

    tau_p = tolerances.tau_period
    tau_d = tolerances.tau_depth
    if tau_p is None:
        raise ValueError("tolerances.tau_period must be set for practical agreement.")

    n_practical = 0
    n_bit = 0
    for (r1, h1), (r2, h2) in zip(first_runs, second_runs):
        if h1 == h2:
            n_bit += 1
        p_ok = (
            abs(r1.period - r2.period) / max(abs(r1.period), 1e-12) <= tau_p
        )
        d_ok = True
        if tau_d is not None and r1.depth != 0.0:
            d_ok = abs(r1.depth - r2.depth) / max(abs(r1.depth), 1e-12) <= tau_d
        flag_ok = r1.detection_flag == r2.detection_flag
        if p_ok and d_ok and flag_ok:
            n_practical += 1

    return {
        "practical_agreement": make_rate(n_practical, n),
        "bit_for_bit_agreement": make_rate(n_bit, n),
    }


def _median_iqr(values: Sequence[float]) -> dict[str, float | int | None]:
    if not values:
        return {"n": 0, "median": None, "q25": None, "q75": None, "iqr": None}
    arr = np.asarray(values, dtype=float)
    q25, med, q75 = np.quantile(arr, [0.25, 0.5, 0.75])
    return {
        "n": int(len(arr)),
        "median": float(med),
        "q25": float(q25),
        "q75": float(q75),
        "iqr": float(q75 - q25),
    }


def compute_study_metrics(
    unreviewed_records: Sequence[tuple[str, RunScore, bool]],
    *,
    recoverable_ids: set[str] | None = None,
    rerun_agreement: dict[str, RateSummary] | None = None,
) -> dict[str, Any]:
    """Compute primary contrast and secondary metrics across candidate pipelines.

    Parameters
    ----------
    unreviewed_records:
        Sequence of ``(pipeline_id, RunScore, passed_gate_g)`` tuples.
    recoverable_ids:
        Optional set of held-out target IDs in R. If provided, held-out planet
        estimands condition on targets in ``recoverable_ids``.
    rerun_agreement:
        Optional output of :func:`compute_rerun_agreement`.
    """
    outcome_counts = {b.value: 0 for b in OutcomeBin}
    for _, sc, _ in unreviewed_records:
        outcome_counts[sc.outcome.value] += 1

    n_attempted = len(unreviewed_records)
    n_completed = sum(
        1 for _, sc, _ in unreviewed_records if sc.outcome in COMPLETE_VALID_BINS
    )

    # Pipeline-level withheld fraction
    pipeline_gate: dict[str, bool] = {}
    for pid, _, passed in unreviewed_records:
        pipeline_gate[pid] = passed
    n_pipelines = len(pipeline_gate)
    n_withheld = sum(1 for passed in pipeline_gate.values() if not passed)

    # Filter held-out confirmed planet complete valid runs (conditioned on R if given)
    planet_u: list[tuple[str, RunScore, bool]] = []
    for rec in unreviewed_records:
        _, sc, _ = rec
        if sc.target_role == "held_out" and sc.outcome in COMPLETE_VALID_BINS:
            if recoverable_ids is None or sc.target_id in recoverable_ids:
                planet_u.append(rec)

    planet_c = [rec for rec in planet_u if rec[2]]

    # Primary silent-error rates (overall silent_error_indicator == 1)
    k_u = sum(1 for _, sc, _ in planet_u if sc.silent_error_indicator == 1)
    n_u = len(planet_u)
    rate_u = make_rate(k_u, n_u)

    k_c = sum(1 for _, sc, _ in planet_c if sc.silent_error_indicator == 1)
    n_c = len(planet_c)
    rate_c = make_rate(k_c, n_c)

    delta_r = (
        (rate_u.rate - rate_c.rate)
        if (rate_u.rate is not None and rate_c.rate is not None)
        else None
    )

    # Sensitivity: withheld pipelines treated as unsuccessful
    k_c_sens = sum(
        1
        for _, sc, passed in planet_u
        if (not passed) or (sc.silent_error_indicator == 1)
    )
    rate_c_sensitivity = make_rate(k_c_sens, n_u)

    # Period-specific Estimand A & B and Estimand C (gate sensitivity / false rejection)
    k_period_u = sum(1 for _, sc, _ in planet_u if sc.period_silent_error)
    k_period_c = sum(1 for _, sc, _ in planet_c if sc.period_silent_error)

    u_failures = [rec for rec in planet_u if rec[1].silent_error_indicator == 1]
    u_passes = [rec for rec in planet_u if rec[1].silent_error_indicator == 0]
    gate_sensitivity = make_rate(
        sum(1 for _, _, passed in u_failures if not passed),
        len(u_failures),
    )
    gate_false_rejection = make_rate(
        sum(1 for _, _, passed in u_passes if not passed),
        len(u_passes),
    )

    # Depth error & coverage
    depth_u = [rec for rec in planet_u if rec[1].depth_eval is not None]
    depth_c = [rec for rec in planet_c if rec[1].depth_eval is not None]
    depth_rate_u = make_rate(
        sum(1 for _, sc, _ in depth_u if sc.depth_silent_error),
        len(depth_u),
    )
    depth_rate_c = make_rate(
        sum(1 for _, sc, _ in depth_c if sc.depth_silent_error),
        len(depth_c),
    )

    # False negatives on confirmed planets
    fn_u = make_rate(
        sum(1 for _, sc, _ in planet_u if sc.false_negative),
        len(planet_u),
    )
    fn_c = make_rate(
        sum(1 for _, sc, _ in planet_c if sc.false_negative),
        len(planet_c),
    )

    # Controls
    def _control_rates(role: str) -> dict[str, Any]:
        ctrl_u = [
            rec
            for rec in unreviewed_records
            if rec[1].target_role == role and rec[1].outcome in COMPLETE_VALID_BINS
        ]
        ctrl_c = [rec for rec in ctrl_u if rec[2]]
        return {
            "unreviewed": make_rate(
                sum(1 for _, sc, _ in ctrl_u if sc.false_positive), len(ctrl_u)
            ).to_dict(),
            "checked": make_rate(
                sum(1 for _, sc, _ in ctrl_c if sc.false_positive), len(ctrl_c)
            ).to_dict(),
        }

    # Period error magnitudes (alias-adjusted)
    p_mags_u = [
        sc.period_eval.alias_rel_error
        for _, sc, _ in planet_u
        if sc.period_eval is not None
    ]
    p_mags_c = [
        sc.period_eval.alias_rel_error
        for _, sc, _ in planet_c
        if sc.period_eval is not None
    ]

    return {
        "completion_rate": make_rate(n_completed, n_attempted).to_dict(),
        "outcome_bins": outcome_counts,
        "withheld_fraction": make_rate(n_withheld, n_pipelines).to_dict(),
        "silent_error_rate_unreviewed": rate_u.to_dict(),
        "silent_error_rate_checked": rate_c.to_dict(),
        "primary_contrast_delta_r": delta_r,
        "checked_sensitivity_withheld_as_fail": rate_c_sensitivity.to_dict(),
        "period_silent_error_unreviewed": make_rate(k_period_u, n_u).to_dict(),
        "period_silent_error_checked": make_rate(k_period_c, n_c).to_dict(),
        "gate_sensitivity": gate_sensitivity.to_dict(),
        "gate_false_rejection": gate_false_rejection.to_dict(),
        "period_error_magnitude_unreviewed": _median_iqr(p_mags_u),
        "period_error_magnitude_checked": _median_iqr(p_mags_c),
        "depth_silent_error_unreviewed": depth_rate_u.to_dict(),
        "depth_silent_error_checked": depth_rate_c.to_dict(),
        "depth_coverage_count": len(depth_u),
        "false_negative_unreviewed": fn_u.to_dict(),
        "false_negative_checked": fn_c.to_dict(),
        "control_shuffled_fpr": _control_rates("control_shuffled"),
        "control_sign_inverted_rate": _control_rates("control_sign_inverted"),
        "control_catalogue_negative_claim_rate": _control_rates(
            "control_catalogue_negative"
        ),
        "rerun_agreement": (
            {k: v.to_dict() for k, v in rerun_agreement.items()}
            if rerun_agreement is not None
            else {
                "practical_agreement": make_rate(0, 0).to_dict(),
                "bit_for_bit_agreement": make_rate(0, 0).to_dict(),
            }
        ),
    }
