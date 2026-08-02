from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_friday_remains_foundation_only_before_phase_65() -> None:
    gate = json.loads(
        (ROOT / "policies/friday_pre_phase_6_5_gate.json").read_text(
            encoding="utf-8"
        )
    )
    assert gate["state"] == "foundation_only_waiting_for_alice_phase_6_5"

    allowed_top_level = {
        ".github",
        ".gitattributes",
        ".gitignore",
        "README.md",
        "docs",
        "policies",
        "requirements-dev.txt",
        "src",
        "tests",
    }
    present = {path.name for path in ROOT.iterdir() if path.name != ".git"}
    assert present <= allowed_top_level

    source_children = {
        path.name
        for path in (ROOT / "src").iterdir()
        if path.name != "__pycache__"
    }
    assert source_children <= {"product_family"}

    test_children = {
        path.name
        for path in (ROOT / "tests").iterdir()
        if path.name != "__pycache__"
    }
    assert test_children <= {"governance"}


def test_friday_contains_no_private_cross_product_coupling() -> None:
    forbidden = [
        "C:" + "\\" + "ALICE_Vault",
        "C:" + "\\" + "A.L.I.C.E-main",
        "rayan_" + "person_model",
        "private_" + "persona_source",
        "companion_" + "persona",
        "from " + "alice_",
        "import " + "alice_",
    ]
    suffixes = {".md", ".json", ".py", ".yml", ".yaml", ".txt"}
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in suffixes:
            continue
        text = path.read_text(encoding="utf-8")
        for marker in forbidden:
            assert marker not in text, f"{marker!r} found in {path.relative_to(ROOT)}"
