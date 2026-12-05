# Challenge 001 — Period alias

Synthetic and deterministic. Do not use real observations. Do not publish reserved cases.

The call is not open until someone outside this setup repeats the path from a clean environment.

## Contract

- Unit: days
- Candidate under test: a reported period of 7 for a true period of 3.5
- Strict tolerance: the protocol's tolerance, not a value the candidate chooses
- Exact 3.5 against 3.5 passes when the other required fields are present
- A doubled period is rejected under the strict check
- Harmonic sensitivity is recorded separately and is not the strict verdict
- A missing reference is not a pass

## Masked control

The assignment states a local run of this repository's generator and period evaluator: 1,297 original samples, 24 of which separate 3.5 from 7 days. After those 24 are removed, 1,273 samples remain and the two series match. That count is not re-run on this branch. The label "insufficient evidence" for that masked control is a requirement of this challenge. It is not a function of the current harness and it is not a BRIK64 run.

## Deliver only under your contribution directory

- PCD modules and a manifest. Do not replace the faulty fixture when you try a correction; keep it marked
- Command log
- Expected category from this contract and the observed category
- Provenance, including `brik64 version --json` and the skills SHA you actually used
- SHA-256 of the PCD

If a field cannot be represented in the installed profile, list it as pending. Do not hard-code a result and do not hide Python in the fixture.
