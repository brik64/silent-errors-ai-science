# Contributing to This Project

This repository maintains a frozen seed and two independent live tracks so both approaches can be compared fairly under the same shared harness.

## Allowed Folders by PR Type

| PR Type | Allowed Folders | Read-Only (Must Not Edit) |
|---|---|---|
| **Python track PR** | `/tracks/python/` | `/seed/`, `/tracks/pcd/`, `/harness/`, `tests/` |
| **PCD track PR** | `/tracks/pcd/` | `/seed/`, `/tracks/python/`, `/harness/`, `tests/` |
| **Documentation / protocol review PR** | `README.md`, `CONTRIBUTING.md`, `COMPARISON.md`, `docs/` | `/seed/`, `/tracks/`, `/harness/` |

### Read-Only Rules

- `/seed/python/`, `/seed/pcd-v0.1.4/`, and `/seed/SEED.md` are **permanently frozen**. Do not edit them.
- `/harness/` and `tests/` are **read-only** for both tracks. Neither track may change tests, tolerances, evaluators, or synthetic generators to make its own changes pass.

## Required PR Declaration

Every pull request must include the following fields in its description:

1. **Purpose**: What problem or requirement change the PR addresses.
2. **Base**: Commit SHA from `main` on which the PR is based.
3. **Diff**: Summary of files added or modified within the allowed folder.
4. **Acceptance cases**: Concrete input/expected-output cases (including valid, violation, and edge/inconclusive cases where applicable).
5. **Commands**: Exact commands executed to test or validate the change (for example `python3 harness/run_tests.py tracks/python -v` or `brik64 validate --suite ...`).
6. **Environment**: OS, Python version, BRIK64 CLI version (if used), and skills SHA (if used).
7. **Hashes**: SHA-256 digests of modified or newly generated artifacts.
8. **Result**: Exact observed exit codes and verdicts (`PASS`, `REJECT`, `INCONCLUSIVE`, or tool failure kept strictly separate).
9. **Limitations**: What was not tested, what could not be represented, or any known gaps.
10. **AI use**:
    - **Provider**: e.g., Google, Anthropic, OpenAI, or `none`
    - **Model**: exact model name and effort/mode if applicable
    - **Harness / tool**: e.g., CLI, IDE, or agent harness version
    - **Role**: what the model drafted, reviewed, or executed
    - **Human reviewer**: name/handle of the human who reviewed and approved the PR

## Challenge Contributions (`contributions/`)

Challenge entries under `contributions/` follow the pinned skills commit `71d4bdeb9c3bdc5c6672f0f008c886ab9ca4eea1` and the `validate-logics` CLI workflow. They do not change the Python reference.

## Hygiene Rules

- Never commit secrets, API keys, tokens, or personal filesystem paths.
- Keep all repository text in English.
- Never invent test passes, coverage numbers, or validation verdicts.
