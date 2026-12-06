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

The count is unmeasured on this branch; see [docs/CSO-001-COUNT-UNMEASURED.md](../docs/CSO-001-COUNT-UNMEASURED.md). The 3.5-day versus 7-day period describes the alias definition, not a result.

## Deliver only under your contribution directory

- PCD modules and a manifest. Do not replace the faulty fixture when you try a correction; keep it marked
- Command log
- Expected category from this contract and the observed category
- Provenance, including `brik64 version --json` and the skills SHA you actually used
- SHA-256 of the PCD

If a field cannot be represented in the installed profile, list it as pending. Do not hard-code a result and do not hide Python in the fixture.
