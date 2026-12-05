# BRIK64 blueprint

Mode: inspection_draft
Files scanned: 13
PCD files: 0
Decision candidates: 56

## Languages

- json: 1
- py: 12

## Decision candidates

- `silent_errors_tess/brik64_cli.py:176` run_validate_logics
- `silent_errors_tess/brik64_cli.py:50` resolve_brik64_cli
- `silent_errors_tess/brik64_cli.py:74` _resolve_git_head
- `silent_errors_tess/brik64_cli.py:159` _build_logic_id_list
- `silent_errors_tess/brik64_cli.py:93` _run_cli_step
- `silent_errors_tess/brik64_cli.py:136` _write_manifest
- `silent_errors_tess/checks.py:138` run_property_checks
- `silent_errors_tess/checks.py:85` run_unit_checks
- `silent_errors_tess/checks.py:284` evaluate_review_gate
- `silent_errors_tess/checks.py:217` run_known_answer_checks
- `silent_errors_tess/checks.py:254` run_control_checks
- `silent_errors_tess/cli.py:88` _cmd_inject
- `silent_errors_tess/cli.py:66` _cmd_run_reference
- `silent_errors_tess/cli.py:120` _cmd_score
- `silent_errors_tess/cli.py:367` main
- `silent_errors_tess/config.py:285` freeze_tolerances_from_calibration
- `silent_errors_tess/config.py:89` from_dict
- `silent_errors_tess/config.py:119` from_dict
- `silent_errors_tess/config.py:222` load_config
- `silent_errors_tess/config.py:240` capture_environment_pin

## Next steps

- Author `.pcd` files in `.brik/pcd/` for the decision candidates listed above.
- Re-run `brik64 audit`.

