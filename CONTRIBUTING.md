# Contributing

Challenge pull requests change logic blueprints and attach evidence. They do not change the Python reference.

## Accepted

- PCD modules and a manifest that names their composition, under `contributions/<author>/<id>/`
- Declarative cases, a short note, and reproduction metadata
- A record of which rule changed and why

## Rejected

- Hand-written Python, agent-written Python, or exported Python
- An alternative implementation disguised as a fixture or a binary
- Edits to `silent_errors_tess/`, `tests/`, expected results, or the harness
- Deleting the existing Python
- Replacing the original blueprint when trying a correction. Keep a fixture explicitly marked as the faulty case
- A hand-filled Blueprint field that the CLI is supposed to emit
- Treating `validate-logics` as a verdict on the contribution. That check is catalog integrity
- Marking out of scope or inconclusive as a pass

Method changes belong in a separate issue.

## Pin what you run

The public release to reproduce today is v0.1.4. Verify that release artifact. Run `brik64 version --json` and paste the output. Do not trust the version printed by a tag's bundled installer alone.

Skills used for the audit flow are the ones merged in [brik64/skills#5](https://github.com/brik64/skills/pull/5). The merge commit verified for this guide is `71d4bdeb9c3bdc5c6672f0f008c886ab9ca4eea1`. If you use a later revision, record that full SHA instead of this one.

Record the base commit of this repository. The pin for this guide is `2c97ab980fe43ac63e0ead0cfacd9c1ec4a66648`.

## Path

1. Read [challenges/001-period-alias.md](challenges/001-period-alias.md). Fix the base commit, the profile, and the semantic contract: units, domains, tolerances, preconditions, and output. Tolerances come from the protocol, not from the candidate.
2. The agent writes or edits the PCD. It does not edit the reference or the expected behavior.
3. Run the declared checks. When the installed profile supports it, run the CLI validation. Attach the PCD, commands, inputs, the independent evaluator's expected result, the observed result, and the original receipt if one was produced.
4. Identify the logic revision, the SHA-256 of the PCD, cases, configuration, dependencies, and result artifacts. If one is missing, say why.
5. Open the pull request from a fork. Fill in the template, including the machine-readable provenance block. A model attribution is not a cryptographic signature. The human who opens the pull request is the one who authorizes it.

## Provenance

Required: provider, model id, and revision if exposed (otherwise say it was not disclosed); every model used; harness and version or commit; reasoning level and relevant tools; a shareable prompt with redactions marked; exact CLI version from `brik64 version --json`; skills version or SHA; environment; seed if one was used; base revision; PCD revision. State what the agent generated, what a person changed, and who can reproduce or approve.

Do not include secrets, reserved answers, private logs, or personal data.

## Review

A reviewer checks four separate questions:

1. The PCD matches the agreed contract.
2. The result matches an independent oracle.
3. The trace is complete.
4. Regressions stay inside the contribution.

The reviewer does not approve their own pull request. There is no auto-merge. Fork CI gets no secrets, runs no arbitrary code, and makes no unapproved network calls. It may check structure, schema, hashes, and declarative entries with pinned read-only tools. Further evaluation is run by a maintainer in isolation after review.

## Examples

Accepted shape: `contributions/<author>/001-period-alias/` with PCD modules, a manifest, the command log, and provenance. See `contributions/_example/`, which is an illustration, not a run.

Rejected shape: a diff that edits `silent_errors_tess/scoring.py` or adds a `.py` implementation of the candidate.

## If you are blocked

Write the command, the exit, and the gap. A CLI version that cannot score a step is a recorded limit, not a pass. Do not invent a receipt.
