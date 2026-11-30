"""Tests of templates/output-demo.sh (binding format template of the console output)."""
from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

DEMO = Path(__file__).resolve().parents[1] / "templates" / "output-demo.sh"
LIB = DEMO.parents[1] / "tools" / "output.sh"
ESC = "\x1b["


def run(*args: str, **env: str) -> subprocess.CompletedProcess[str]:
    """Run the demo with extra environment variables.

    Args:
        *args: Arguments of the demo.
        **env: Environment variables to set (others are removed first).

    Returns:
        The finished process with its output.
    """
    base = {key: value for key, value in os.environ.items()
            if key not in ("NO_COLOR", "FORCE_COLOR")}
    return subprocess.run(["bash", str(DEMO), *args], env=base | env, text=True,
                          capture_output=True, check=False, timeout=300)


def test_plain_text_in_a_pipe() -> None:
    """Without a terminal the output has no colour codes and the run passes."""
    done = run()
    assert done.returncode == 0
    assert ESC not in done.stdout
    assert "══ Result  DONE" in done.stdout and "Bit-identical: YES" in done.stdout


def test_colour_rules() -> None:
    """FORCE_COLOR switches colours on; NO_COLOR wins over FORCE_COLOR."""
    assert ESC in run(FORCE_COLOR="1").stdout
    assert ESC not in run(FORCE_COLOR="1", NO_COLOR="1").stdout


def test_failing_gate() -> None:
    """--fail ends at the test gate with exit code 1 and the undo command."""
    failed = run("--fail")
    assert failed.returncode == 1
    assert "✘ FAIL" in failed.stdout and "nothing pushed, develop unchanged" in failed.stdout
    assert "Time measurement" not in failed.stdout


def test_units() -> None:
    """--units names each unit with number and total, ends each with one result line."""
    done = run("--units")
    assert done.returncode == 1
    lines = done.stdout.splitlines()
    assert any(line.startswith("══ Analysing 5 file(s) with ") for line in lines)
    names = [line for line in lines if line.startswith("▶ File ")]
    assert [line.split()[2] for line in names] == [f"{n}/5" for n in range(1, 6)]
    results = [line for line in lines if line.lstrip().startswith(("✔ PASS", "✘ FAIL", "– SKIP"))]
    assert len(results) == 5
    assert "moov atom not found" in done.stdout
    assert "Result: 3 done, 1 failed, 1 skipped - 15:40 total" in done.stdout


def test_titles_have_one_width() -> None:
    """Every block title has the same width, also with colours and multi-byte characters."""
    for done in (run(), run(FORCE_COLOR="1"), run("--units")):
        plain = re.sub(r"\x1b\[[0-9;]*m", "", done.stdout)
        widths = {len(line) for line in plain.splitlines() if line.startswith("══ ")}
        assert len(widths) == 1, widths


def test_english_dialogs() -> None:
    """The template asks with [y/N] and contains no German letters."""
    text = DEMO.read_text(encoding="utf-8")
    assert "? [y/N] " in text
    assert not set("äöüÄÖÜß") & set(text)


def test_library_leaves_the_caller_alone() -> None:
    """Sourcing output.sh sets no locale for the caller and pads by characters."""
    script = f'unset LC_ALL; source "{LIB}"; pass "a · b" "1:00"; echo "LC_ALL=${{LC_ALL:-}}"'
    done = subprocess.run(["bash", "-c", script], env={"PATH": os.environ["PATH"], "NO_COLOR": "1"},
                          text=True, capture_output=True, check=True, timeout=300)
    first, last = done.stdout.splitlines()
    assert first == "  ✔ PASS  " + "a · b".ljust(44) + " 1:00"
    assert last == "LC_ALL="
