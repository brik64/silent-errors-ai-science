"""Structure checks for challenge contributions. No network. No CLI."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "contributions" / "_example"


def test_example_is_marked_as_not_evidence() -> None:
    manifest = json.loads((EXAMPLE / "manifest.json").read_text())
    assert manifest["evidence"] is False
    assert "not recorded" in (EXAMPLE / "EXAMPLE.md").read_text()


def test_challenge_rejects_participant_python_in_docs() -> None:
    guide = (ROOT / "CONTRIBUTING.md").read_text()
    assert "They do not change the Python reference." in guide
    assert "validate-logics" in guide
    assert "71d4bdeb9c3bdc5c6672f0f008c886ab9ca4eea1" in guide
