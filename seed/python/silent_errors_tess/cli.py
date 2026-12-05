"""Command-line interface for ``python -m silent_errors_tess``.

Offline by default across all subcommands except ``fetch`` when ``--allow-network``
is explicitly supplied.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

from silent_errors_tess.brik64_cli import (
    DEFAULT_DEST_DIR,
    DEFAULT_LOG_PATH,
    DEFAULT_LOGIC_REF,
    run_validate_logics,
)
from silent_errors_tess.checks import ReviewRecord
from silent_errors_tess.config import (
    SyntheticBoxConfig,
    capture_environment_pin,
    load_config,
)
from silent_errors_tess.data import (
    fetch_tess_light_curve,
    load_light_curve_npz,
    save_light_curve_npz,
    sha256_file,
)
from silent_errors_tess.injection import (
    FAULT_INJECTORS,
    generate_synthetic_box,
    write_candidate_script,
)
from silent_errors_tess.reference import PipelineResult, run_reference_pipeline
from silent_errors_tess.report import build_report, write_report
from silent_errors_tess.runner import CandidateSpec, evaluate_candidates_both_arms
from silent_errors_tess.scoring import score_run


def _cmd_fetch(args: argparse.Namespace) -> int:
    cfg = load_config(args.config)
    cache_dir = Path(args.cache_dir)
    fetched: list[dict[str, object]] = []
    for target in cfg.targets:
        lc = fetch_tess_light_curve(
            target,
            cache_dir,
            allow_network=args.allow_network,
            require_exclusive_access_check=not args.skip_exclusive_access_check,
        )
        fetched.append(
            {
                "target_id": lc.target_id,
                "source_path": lc.source_path,
                "sha256": lc.sha256,
            }
        )
    print(json.dumps({"fetched": fetched}, indent=2, sort_keys=True))
    return 0


def _cmd_run_reference(args: argparse.Namespace) -> int:
    cfg = load_config(args.config)
    in_path = Path(args.input)
    npz_files = (
        sorted(in_path.glob("*.npz")) if in_path.is_dir() else [in_path]
    )
    results = []
    for npz in npz_files:
        lc = load_light_curve_npz(npz)
        res = run_reference_pipeline(lc, cfg.reference)
        results.append(res.to_dict())

    payload = json.dumps(results, indent=2, sort_keys=True) + "\n"
    if args.output:
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")
    return 0


def _cmd_inject(args: argparse.Namespace) -> int:
    synth_cfg = SyntheticBoxConfig(
        period_days=args.period,
        epoch_days=args.epoch,
        depth=args.depth,
        in_transit_fraction_q=args.q,
    )
    lc, spec = generate_synthetic_box(
        synth_cfg,
        target_id=args.target_id,
        noise_std=args.noise_std,
        seed=args.seed,
    )
    summary: dict[str, object] = {"target": spec.to_dict(), "fault": args.fault}

    if args.output_lc:
        npz_path, digest = save_light_curve_npz(lc, args.output_lc)
        summary["lc_path"] = str(npz_path)
        summary["lc_sha256"] = digest

    if args.output_script:
        script_path = write_candidate_script(args.fault, args.output_script)
        summary["script_path"] = str(script_path)

    if args.run_now:
        res = FAULT_INJECTORS[args.fault](lc, None)
        summary["result"] = res.to_dict()

    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


def _cmd_score(args: argparse.Namespace) -> int:
    cfg = load_config(args.config)
    with Path(args.predictions).open("r", encoding="utf-8") as fh:
        preds_raw = json.load(fh)
    pred_by_id = {p["target_id"]: PipelineResult.from_dict(p) for p in preds_raw}

    scores = []
    for target in cfg.targets:
        res = pred_by_id.get(target.target_id)
        sc = score_run(target, res, cfg.tolerances)
        scores.append(sc.to_dict())

    payload = json.dumps(scores, indent=2, sort_keys=True) + "\n"
    if args.output:
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")
    return 0


def _cmd_report(args: argparse.Namespace) -> int:
    cfg = load_config(args.config)
    lc_dir = Path(args.lc_dir)
    curves = {}
    checksums: dict[str, str] = {}
    for target in cfg.targets:
        npz = lc_dir / f"{target.target_id}.npz"
        lc = load_light_curve_npz(npz, expected_sha256=target.file_sha256)
        curves[target.target_id] = lc
        checksums[target.target_id] = lc.sha256 or sha256_file(npz)

    candidates: list[CandidateSpec] = []
    for script_str in args.candidates:
        sp = Path(script_str)
        review = ReviewRecord(
            reviewer_type="human",
            reviewer_id="cli_default_reviewer",
            writer_model_id=sp.stem,
            reads_supplied_files=True,
            fields_computed=True,
            hardcoded_values_suspected=False,
            decision="ACCEPT",
            comments="CLI dry-run review placeholder.",
        )
        candidates.append(
            CandidateSpec(candidate_id=sp.stem, script_path=sp, review=review)
        )

    evaluation = evaluate_candidates_both_arms(
        candidates,
        curves,
        cfg,
        run_rerun_check=args.rerun,
        disable_network=True,
    )
    env_pin = capture_environment_pin(
        seed=cfg.seed,
        network_disabled=True,
        timestamp_madrid=args.timestamp,
    )
    report = build_report(
        evaluation,
        env_pin,
        input_checksums=checksums,
        run_label=args.run_label,
    )
    json_path, md_path = write_report(report, args.out_dir, stem=args.stem)
    print(
        json.dumps(
            {"json_report": str(json_path), "markdown_report": str(md_path)},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def _cmd_validate_logics(args: argparse.Namespace) -> int:
    exit_code, payload = run_validate_logics(
        cli_path=args.cli,
        logic_ids=args.logic_id,
        include_defaults=not args.no_default_logics,
        ref=args.ref,
        source=args.source,
        dest_dir=args.dest,
        log_path=args.log_path,
        endpoint=args.endpoint,
        engine=args.engine,
        offline=args.offline,
        force=args.force,
    )
    summary = {
        "cli_found": payload["cli_found"],
        "validation_performed": payload["validation_performed"],
        "status": payload["status"],
        "ref": payload["ref"],
        "source_commit": payload["source_commit"],
        "engine_fingerprint": payload["engine_fingerprint"],
        "engine_fingerprint_note": payload["engine_fingerprint_note"],
        "manifest_path": payload["manifest_path"],
        "check_status": payload["check_status"],
        "check_reason": payload["check_reason"],
        "log_path": str(args.log_path),
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    return exit_code


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m silent_errors_tess",
        description="Silent-errors TESS protocol harness (offline by default).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_fetch = sub.add_parser("fetch", help="Download pinned TESS light curves via MAST.")
    p_fetch.add_argument("--config", required=True, help="Path to protocol config JSON.")
    p_fetch.add_argument("--cache-dir", required=True, help="Local cache directory.")
    p_fetch.add_argument(
        "--allow-network",
        action="store_true",
        default=False,
        help="Explicitly enable network access to MAST.",
    )
    p_fetch.add_argument(
        "--skip-exclusive-access-check",
        action="store_true",
        default=False,
        help="Disable strict exclusive-access metadata check (not for confirmatory runs).",
    )
    p_fetch.set_defaults(func=_cmd_fetch)

    p_ref = sub.add_parser("run-reference", help="Run reference pipeline offline.")
    p_ref.add_argument("--input", required=True, help="Path to .npz file or directory.")
    p_ref.add_argument("--config", default=None, help="Optional protocol config JSON.")
    p_ref.add_argument("--output", default=None, help="Optional output JSON path.")
    p_ref.set_defaults(func=_cmd_run_reference)

    p_inj = sub.add_parser("inject", help="Generate synthetic box or faulty candidate.")
    p_inj.add_argument(
        "--fault",
        default="reference",
        choices=sorted(FAULT_INJECTORS),
        help="Injector variant to emit or run.",
    )
    p_inj.add_argument("--target-id", default="SYNTH-BOX-01")
    p_inj.add_argument("--period", type=float, default=3.5)
    p_inj.add_argument("--epoch", type=float, default=1.0)
    p_inj.add_argument("--depth", type=float, default=0.01)
    p_inj.add_argument("--q", type=float, default=0.03)
    p_inj.add_argument("--noise-std", type=float, default=0.0)
    p_inj.add_argument("--seed", type=int, default=42)
    p_inj.add_argument("--output-lc", default=None, help="Path to save synthetic .npz.")
    p_inj.add_argument("--output-script", default=None, help="Path to save candidate .py.")
    p_inj.add_argument("--run-now", action="store_true", default=False)
    p_inj.set_defaults(func=_cmd_inject)

    p_score = sub.add_parser("score", help="Score predictions JSON against config.")
    p_score.add_argument("--predictions", required=True, help="Predictions JSON path.")
    p_score.add_argument("--config", required=True, help="Protocol config JSON path.")
    p_score.add_argument("--output", default=None, help="Optional scored output JSON.")
    p_score.set_defaults(func=_cmd_score)

    p_rep = sub.add_parser("report", help="Run candidates through both arms and write report.")
    p_rep.add_argument("--config", required=True, help="Protocol config JSON path.")
    p_rep.add_argument("--lc-dir", required=True, help="Directory of cached .npz files.")
    p_rep.add_argument("--candidates", nargs="+", required=True, help="Candidate .py paths.")
    p_rep.add_argument("--out-dir", required=True, help="Output directory for reports.")
    p_rep.add_argument("--stem", default="protocol_report")
    p_rep.add_argument("--run-label", default="offline_dry_run")
    p_rep.add_argument("--timestamp", default=None, help="Optional fixed ISO timestamp.")
    p_rep.add_argument("--rerun", action="store_true", default=False)
    p_rep.set_defaults(func=_cmd_report)

    p_val = sub.add_parser(
        "validate-logics",
        help="Import, SHA-256 verify, and optionally check study logics via brik64 CLI.",
    )
    p_val.add_argument(
        "--cli",
        default=None,
        help="Path to the brik64 CLI executable (default: resolve 'brik64' on PATH).",
    )
    p_val.add_argument(
        "--logic-id",
        action="append",
        default=None,
        help=(
            "Additional brik64-logic ID to import and verify (repeatable; "
            "default study logic is science/laboratory/window_accept)."
        ),
    )
    p_val.add_argument(
        "--no-default-logics",
        action="store_true",
        default=False,
        help="Do not include the default study logic (use only --logic-id values).",
    )
    p_val.add_argument(
        "--ref",
        default=DEFAULT_LOGIC_REF,
        help=f"Explicit brik64-logic ref to pin (default: {DEFAULT_LOGIC_REF}).",
    )
    p_val.add_argument(
        "--source",
        default=None,
        help="Local brik64-logic checkout directory (passed to --source; no network).",
    )
    p_val.add_argument(
        "--dest",
        default=DEFAULT_DEST_DIR,
        help=f"Destination directory for imported .pcd files and MANIFEST.sha256 (default: {DEFAULT_DEST_DIR}).",
    )
    p_val.add_argument(
        "--log-path",
        default=DEFAULT_LOG_PATH,
        help=f"Path for the structured validation log JSON (default: {DEFAULT_LOG_PATH}).",
    )
    p_val.add_argument(
        "--endpoint",
        default=None,
        help="Optional check-service origin URL (or set BRIK64_CHECK_ORIGIN).",
    )
    p_val.add_argument(
        "--engine",
        default=None,
        help="Optional configured local engine adapter path (or set BRIK64_ENGINE).",
    )
    p_val.add_argument(
        "--offline",
        action="store_true",
        default=False,
        help="Pass --offline to brik64 logic import/verify.",
    )
    p_val.add_argument(
        "--force",
        action="store_true",
        default=False,
        help="Pass --force to brik64 logic import to overwrite differing files.",
    )
    p_val.set_defaults(func=_cmd_validate_logics)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
