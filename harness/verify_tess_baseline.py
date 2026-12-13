#!/usr/bin/env python3
"""Verify the exported WASP-18 b trial records; this does not rerun the analysis."""

from __future__ import annotations

import gzip
import hashlib
import json
import math
import struct
from pathlib import Path

EVIDENCE = Path(__file__).resolve().parents[1] / "docs/evidence/wasp-18b-2026-12-13"
ROW = struct.Struct(">5d")  # period, power, depth, duration, epoch
TRIALS = 2_000


def load_record(sector: int, role: str, expected_hash: str) -> bytes:
    with gzip.open(EVIDENCE / f"s{sector}-{role}.f64be.gz", "rb") as stream:
        raw = stream.read((TRIALS + 1) * ROW.size)
    if len(raw) != TRIALS * ROW.size:
        raise ValueError(f"S{sector} {role}: wrong byte count")
    if hashlib.sha256(raw).hexdigest() != expected_hash:
        raise ValueError(f"S{sector} {role}: SHA-256 mismatch")
    return raw


def verify() -> None:
    manifest = json.loads((EVIDENCE / "manifest.json").read_text(encoding="utf-8"))
    seen = []
    for item in manifest["sectors"]:
        sector = item["sector"]
        seen.append(sector)
        reference = load_record(sector, "astropy", item["astropy_sha256"])
        research = load_record(sector, "research", item["research_sha256"])
        if reference != research:
            raise ValueError(f"S{sector}: trial records differ")
        rows = list(ROW.iter_unpack(research))
        if not all(math.isfinite(x) for row in rows for x in row):
            raise ValueError(f"S{sector}: non-finite trial values")
        winner = max(range(TRIALS), key=lambda i: rows[i][1])
        if winner != item["best_trial_index"] or rows[winner][0].hex() != item["best_period_hex"]:
            raise ValueError(f"S{sector}: winning trial does not match manifest")
        print(f"S{sector}: {TRIALS}/{TRIALS} exact across five fields; "
              f"best trial {winner}: {rows[winner][0]:.12f} d")
    if seen != [2, 3, 29]:
        raise ValueError(f"Unexpected sectors: {seen}")
    print("6,000 candidate records match. Verification of exports only; no FITS analysis rerun.")


if __name__ == "__main__":
    verify()
