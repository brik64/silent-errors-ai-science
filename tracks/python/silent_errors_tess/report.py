"""Reproducible JSON and Markdown protocol reporting with environment pin."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from silent_errors_tess.config import EnvironmentPin


def _fmt_rate(rate_dict: dict[str, Any]) -> str:
    k = rate_dict.get("k", 0)
    n = rate_dict.get("n", 0)
    rate = rate_dict.get("rate")
    if n == 0 or rate is None:
        return "not run (0/0)"
    ci_lo = rate_dict.get("ci_low")
    ci_hi = rate_dict.get("ci_high")
    if ci_lo is not None and ci_hi is not None:
        return f"{k}/{n} ({rate:.3f}; 95% CP [{ci_lo:.3f}, {ci_hi:.3f}])"
    return f"{k}/{n} ({rate:.3f})"


def build_report(
    evaluation: dict[str, Any],
    env_pin: EnvironmentPin,
    *,
    input_checksums: dict[str, str] | None = None,
    run_label: str = "offline_synthetic_dry_run",
) -> dict[str, Any]:
    """Assemble a deterministic JSON-serializable report structure."""
    return {
        "report_schema_version": "0.1.0",
        "run_label": run_label,
        "note": (
            "Protocol harness report. Counts and rates reflect only the supplied "
            "manifest; no unlogged or external measurements are included."
        ),
        "environment_pin": env_pin.to_dict(),
        "input_checksums": dict(sorted((input_checksums or {}).items())),
        "recoverable_ids": list(evaluation.get("recoverable_ids", [])),
        "method_limit_ids": list(evaluation.get("method_limit_ids", [])),
        "pilot_below_floor": bool(evaluation.get("pilot_below_floor", False)),
        "metrics": evaluation.get("metrics", {}),
        "gate_results": evaluation.get("gate_results", {}),
        "reference_scores": evaluation.get("reference_scores", []),
        "candidate_script_sha256": dict(
            sorted(evaluation.get("candidate_script_sha256", {}).items())
        ),
    }


def render_markdown_report(report: dict[str, Any]) -> str:
    """Render a concise Markdown report with counts first and rates second."""
    env = report["environment_pin"]
    m = report["metrics"]
    delta_r = m.get("primary_contrast_delta_r")
    delta_str = f"{delta_r:.3f}" if delta_r is not None else "undefined (not run)"

    lines = [
        "# Silent-Errors TESS Protocol Report",
        "",
        f"- **Run label:** `{report['run_label']}`",
        f"- **Note:** {report['note']}",
        f"- **Timestamp (Europe/Madrid):** `{env.get('timestamp_madrid', '')}`",
        f"- **Python:** `{env.get('python_version', '')}`",
        f"- **Seed:** `{env.get('seed', '')}`",
        f"- **Network disabled:** `{env.get('network_disabled', True)}`",
        "",
        "## Environment Pin",
        "",
        "| Package | Version |",
        "| --- | --- |",
    ]
    for pkg, ver in sorted(env.get("packages", {}).items()):
        lines.append(f"| `{pkg}` | `{ver}` |")

    lines.extend(
        [
            "",
            "## Input Checksums",
            "",
        ]
    )
    if report["input_checksums"]:
        lines.append("| Input | SHA-256 |")
        lines.append("| --- | --- |")
        for key, digest in sorted(report["input_checksums"].items()):
            lines.append(f"| `{key}` | `{digest}` |")
    else:
        lines.append("No input checksums recorded.")

    lines.extend(
        [
            "",
            "## Primary Contrast and Secondary Metrics",
            "",
            "| Metric | Count / Rate |",
            "| --- | --- |",
            f"| Completion rate | {_fmt_rate(m.get('completion_rate', {}))} |",
            f"| Withheld fraction (f_withheld) | {_fmt_rate(m.get('withheld_fraction', {}))} |",
            f"| Unreviewed silent-error rate (Arm U) | {_fmt_rate(m.get('silent_error_rate_unreviewed', {}))} |",
            f"| Checked silent-error rate (Arm C) | {_fmt_rate(m.get('silent_error_rate_checked', {}))} |",
            f"| Primary contrast (delta_R = U - C) | {delta_str} |",
            f"| Checked sensitivity (withheld as fail) | {_fmt_rate(m.get('checked_sensitivity_withheld_as_fail', {}))} |",
            f"| Gate sensitivity | {_fmt_rate(m.get('gate_sensitivity', {}))} |",
            f"| Gate false rejection | {_fmt_rate(m.get('gate_false_rejection', {}))} |",
            f"| Depth silent-error rate (Arm U) | {_fmt_rate(m.get('depth_silent_error_unreviewed', {}))} |",
            f"| Depth silent-error rate (Arm C) | {_fmt_rate(m.get('depth_silent_error_checked', {}))} |",
            f"| Shuffled control FPR (Arm U) | {_fmt_rate(m.get('control_shuffled_fpr', {}).get('unreviewed', {}))} |",
            f"| Shuffled control FPR (Arm C) | {_fmt_rate(m.get('control_shuffled_fpr', {}).get('checked', {}))} |",
            f"| Practical re-run agreement | {_fmt_rate(m.get('rerun_agreement', {}).get('practical_agreement', {}))} |",
            f"| Bit-for-bit re-run agreement | {_fmt_rate(m.get('rerun_agreement', {}).get('bit_for_bit_agreement', {}))} |",
            "",
            "## Outcome Bins",
            "",
            "| Bin | Count |",
            "| --- | --- |",
        ]
    )
    for b_name, count in sorted(m.get("outcome_bins", {}).items()):
        lines.append(f"| `{b_name}` | {count} |")

    lines.append("")
    return "\n".join(lines)


def write_report(
    report: dict[str, Any],
    out_dir: str | Path,
    *,
    stem: str = "protocol_report",
) -> tuple[Path, Path]:
    """Write deterministic JSON and Markdown reports to ``out_dir``."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    json_path = out / f"{stem}.json"
    md_path = out / f"{stem}.md"

    json_path.write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    md_path.write_text(render_markdown_report(report), encoding="utf-8")
    return json_path, md_path
