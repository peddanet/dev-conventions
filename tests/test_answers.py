"""Tests of tools/answers.sh and examples/release.conf.sample (bundle)."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def answers(work: Path, script: str, **env: str) -> subprocess.CompletedProcess[str]:
    """Source tools/answers.sh in bash and run a few lines.

    Args:
        work: Project directory (holds pyproject.toml).
        script: Bash lines to run after sourcing.
        **env: Additional environment variables.

    Returns:
        The finished process.
    """
    full = dict(os.environ, **env)
    full.pop("TEST_WORKERS", None)
    return subprocess.run(["bash", "-c", f"source {ROOT / 'tools' / 'answers.sh'}\n{script}"], cwd=work,
                          env=full, text=True, capture_output=True, check=False, timeout=300)


def test_defaults_files_and_xdg(tmp_path: Path) -> None:
    """Defaults, then the user's file, then the project's file; a relative XDG_CONFIG_HOME means ~/.config.

    Args:
        tmp_path: Temporary directory (fixture).
    """
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "demo-tool"\n')
    home = tmp_path / "home"
    done = answers(tmp_path, "answers_load && answers_line", HOME=str(home), XDG_CONFIG_HOME="")
    defaults = "RELEASE_NOW=yes  MERGE_ONLY=yes  PUBLISH=ask  INSTALL=yes  REVIEW=off  SIGN=auto  TEST_WORKERS=free"
    assert done.stdout.strip() == defaults
    (home / ".config" / "dev-conventions").mkdir(parents=True)
    (home / ".config" / "dev-conventions" / "release.conf").write_text("PUBLISH=yes\nINSTALL = no # spaces\n")
    (home / ".config" / "demo-tool").mkdir()
    (home / ".config" / "demo-tool" / "release.conf").write_text("PUBLISH=ask\n")
    done = answers(tmp_path, "answers_load && answers_line", HOME=str(home), XDG_CONFIG_HOME="relative")
    assert "PUBLISH=ask (~/.config/demo-tool/release.conf:1)" in done.stdout
    assert "INSTALL=no (~/.config/dev-conventions/release.conf:2)" in done.stdout


def test_wrong_lines_stop(tmp_path: Path) -> None:
    """An unknown key, a wrong value or a line without '=' stops with exit code 2 and names the line.

    Args:
        tmp_path: Temporary directory (fixture).
    """
    conf = tmp_path / "x.conf"
    for text, expected in (("COLOUR=red\n", "'COLOUR=red'"), ("TEST_WORKERS=lots\n", "'TEST_WORKERS=lots'"),
                           ("REVIEW=yes\n", "'REVIEW=yes'"), ("SIGN=ask\n", "'SIGN=ask'"),
                           ("PUBLISH\n", "expected KEY=VALUE")):
        conf.write_text(text)
        done = answers(tmp_path, f"answers_read {conf}")
        assert done.returncode == 2 and expected in done.stderr and "x.conf:1" in done.stderr


def test_sample_is_valid_and_complete(tmp_path: Path) -> None:
    """The sample is accepted, sets every key and equals the built-in defaults.

    Args:
        tmp_path: Temporary directory (fixture).
    """
    sample = ROOT / "examples" / "release.conf.sample"
    done = answers(tmp_path, f"answers_read {sample} && answers_line")
    assert done.returncode == 0, done.stderr
    for pair in ("RELEASE_NOW=yes", "MERGE_ONLY=yes", "PUBLISH=ask", "INSTALL=yes", "REVIEW=off", "SIGN=auto",
                 "TEST_WORKERS=free"):
        assert f"{pair} (" in done.stdout
