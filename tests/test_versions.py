"""Tests that keep the parts of the bundle at one version (bundle v28/v29, handover chapter 10).

The repository is the only source of the conventions; the account skill is a copy of
skill/SKILL.md. These tests fail while the skill, the handover file and the README name different
versions, or while a reference SHA-256 value in the skill does not match its file.
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skill" / "SKILL.md"


def skill_version() -> tuple[str, str]:
    """Return version and date from the heading of skill/SKILL.md.

    Returns:
        The version number and the date (YYYY-MM-DD).
    """
    found = re.search(r"^# dev-conventions \(handover v(\d+), (\d{4}-\d{2}-\d{2})\)$",
                      SKILL.read_text(encoding="utf-8"), re.MULTILINE)
    assert found is not None, "skill/SKILL.md: heading '# dev-conventions (handover vN, YYYY-MM-DD)' missing"
    return found.group(1), found.group(2)


def test_one_handover_of_the_skill_version() -> None:
    """One handover without version in its name (bundle v29) that states the version and date of the skill."""
    version, date = skill_version()
    handovers = sorted(path.name for path in (ROOT / "docs").glob("dev-conventions-handover*"))
    assert handovers == ["dev-conventions-handover.md", "dev-conventions-handover.pdf"]
    text = (ROOT / "docs" / "dev-conventions-handover.md").read_text(encoding="utf-8")
    assert f"(version {version})" in text and f'date: "{date}"' in text
    assert f"tag `v{version}`" in SKILL.read_text(encoding="utf-8")


def test_readme_names_the_same_version() -> None:
    """The README heading and its newest "New in" section name the version of the skill."""
    version, date = skill_version()
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert readme.startswith(f"# dev-conventions bundle v{version} ({date})\n")
    newest = re.findall(r"^New in v(\d+):", readme, re.MULTILINE)
    assert newest and newest[0] == version


def test_reference_hashes_in_the_skill() -> None:
    """Every reference SHA-256 in the skill is the hash of its file (or of the installer body)."""
    text = SKILL.read_text(encoding="utf-8")
    line = next(line for line in text.splitlines() if line.startswith("Reference SHA-256"))
    pairs = re.findall(r"`([\w./-]+)` ([0-9a-f]{64})(?=[;.])", line)
    assert len(pairs) >= 10, "too few reference hashes found"
    for path, value in pairs:
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == value, f"{path}: hash in SKILL.md"
    body = re.search(r"`templates/install.sh` after the project block ([0-9a-f]{64})", line)
    assert body is not None
    marker = b"# --- end of project block (do not edit below) ---\n"
    installer = (ROOT / "templates" / "install.sh").read_bytes().split(marker, 1)[1]
    assert hashlib.sha256(installer).hexdigest() == body.group(1)
