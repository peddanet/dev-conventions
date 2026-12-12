"""Wording rules of the bundle (bundle v29, handover chapter 10).

Two ambiguous English words may not stand alone in any text file of the repository: the private
term lists of the owner reject them, and a bare allow-list entry would open the privacy gate too
wide. Precise words take their place (toplevel, start, end, first, last, upper, lower, head, tail).
A hyphen separates words, so a hyphenated form counts as the bare word. The words are built from
pieces here so that this file obeys its own rule.
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORDS = ("to" + "p", "bot" + "tom")
PATTERN = re.compile(r"\b(" + "|".join(WORDS) + r")\b", re.IGNORECASE)
BINARY = {".pdf", ".png", ".gif", ".jpg", ".jpeg", ".gz"}


def tracked_files() -> list[Path]:
    """Return the files of the repository (git ls-files; every file when git is not usable).

    Returns:
        Paths of the files.
    """
    done = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=False, timeout=300)
    if done.returncode == 0 and done.stdout:
        return [ROOT / name for name in done.stdout.decode().split("\0") if name]
    return [path for path in ROOT.rglob("*") if path.is_file() and ".git" not in path.parts]


def test_no_bare_ambiguous_words() -> None:
    """No text file of the repository holds one of the two words alone."""
    findings = []
    for path in tracked_files():
        if path.suffix.lower() in BINARY or not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for number, line in enumerate(text.splitlines(), 1):
            if PATTERN.search(line):
                findings.append(f"{path.relative_to(ROOT)}:{number}")
    assert not findings, "bare ambiguous word in: " + ", ".join(findings)


def test_the_pattern_finds_both_forms() -> None:
    """The check sees the bare word and the hyphenated form, not the joined word."""
    assert PATTERN.search("at the " + WORDS[0]) and PATTERN.search(WORDS[0] + "-level")
    assert PATTERN.search(WORDS[1].upper()) and not PATTERN.search(WORDS[0] + "level")
