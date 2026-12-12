"""Tests of reference/mediatools-apply-release.sh: a release that stopped half-way (bundle v28).

The clone has a fake tools/release.sh that notes its arguments; .git/release-state stands for a
release that tools/release.sh stopped. Everything runs in its own HOME, without network.
"""
from __future__ import annotations

import os
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "reference" / "mediatools-apply-release.sh"
FAKE_RELEASE = """#!/usr/bin/env bash
printf '%s\\n' "$*" >> "$FAKE_RELEASE_LOG"
"""


class Clone:
    """A HOME with a mediatools clone, a download folder and the environment."""

    def __init__(self, tmp: Path) -> None:
        """Create HOME, an empty origin, the clone with the fake release script.

        Args:
            tmp: Temporary directory.
        """
        self.home = tmp / "home"
        self.downloads = self.home / "Downloads"
        self.downloads.mkdir(parents=True)
        self.repo = self.home / "Projects" / "mediatools"
        self.log = tmp / "release-calls"
        origin = tmp / "origin.git"
        self.env = {"HOME": str(self.home), "PATH": os.environ["PATH"], "NO_COLOR": "1",
                    "GIT_CONFIG_NOSYSTEM": "1", "MEDIATOOLS_REPO": f"file://{origin}",
                    "FAKE_RELEASE_LOG": str(self.log), "LC_ALL": "C.UTF-8",
                    "APPLY_RELEASE_ALLOW_ROOT": "1"}  # the sandbox may run as root
        self.run("git", "init", "--quiet", "--bare", str(origin))
        self.run("git", "init", "--quiet", "-b", "develop", str(self.repo))
        (self.repo / "src" / "mediatools").mkdir(parents=True)
        init = self.repo / "src" / "mediatools" / "__init__.py"
        init.write_text('__version__ = "1.0.0"\n', encoding="utf-8")
        (self.repo / "tools").mkdir()
        release = self.repo / "tools" / "release.sh"
        release.write_text(FAKE_RELEASE, encoding="utf-8")
        release.chmod(0o755)
        for args in (["config", "user.name", "Test"], ["config", "user.email", "test@example.org"],
                     ["add", "-A"], ["commit", "--quiet", "-m", "base"]):
            self.run("git", "-C", str(self.repo), *args)

    @property
    def state(self) -> Path:
        """Return the state file of a stopped release."""
        return self.repo / ".git" / "release-state"

    @property
    def mark(self) -> Path:
        """Return the note of the archive being released."""
        return self.repo / ".git" / "apply-release-archive"

    @property
    def releases(self) -> Path:
        """Return the releases folder."""
        return self.home / ".local" / "share" / "mediatools" / "releases"

    def run(self, *args: str) -> subprocess.CompletedProcess[str]:
        """Run a command in the test HOME.

        Args:
            *args: Command line.

        Returns:
            The finished process.
        """
        return subprocess.run(args, env=self.env, text=True, capture_output=True, check=False,
                              timeout=300)

    def update(self, *args: str) -> subprocess.CompletedProcess[str]:
        """Run the update script for the clone.

        Args:
            *args: Its options.

        Returns:
            The finished process.
        """
        return self.run("bash", str(SCRIPT), "--repo", str(self.repo), "--downloads",
                        str(self.downloads), *args)

    def calls(self) -> list[str]:
        """Return the argument lines the fake tools/release.sh received."""
        return self.log.read_text(encoding="utf-8").splitlines() if self.log.exists() else []


@pytest.fixture(name="clone")
def fixture_clone(tmp_path: Path) -> Clone:
    """Provide a clone with a stopped release of feature/x and its archive.

    Args:
        tmp_path: Temporary directory (fixture).

    Returns:
        The prepared Clone.
    """
    clone = Clone(tmp_path)
    clone.state.write_text("step\tpush\n", encoding="utf-8")
    archive = clone.downloads / "mediatools-feature-x.tar.gz"
    archive.write_bytes(b"archive")
    clone.mark.write_text(f"feature/x\t{archive}\n", encoding="utf-8")
    return clone


def test_resume_finishes_the_stopped_release(clone: Clone) -> None:
    """--resume runs tools/release.sh --resume, then the archive moves to the releases folder."""
    result = clone.update("--resume", "--yes")
    assert result.returncode == 0, result.stdout + result.stderr
    assert clone.calls() == ["--resume --yes"]
    assert (clone.releases / "mediatools-feature-x.tar.gz").exists()
    assert not (clone.downloads / "mediatools-feature-x.tar.gz").exists()
    assert "applied: feature/x" in result.stdout and not clone.mark.exists()


def test_no_archive_while_a_release_stopped(clone: Clone) -> None:
    """A stopped release blocks every archive: STOP, both commands named, nothing called."""
    result = clone.update("--yes")
    assert result.returncode == 1
    assert "STOP: a release stopped in" in result.stdout
    assert "mediatools update --resume" in result.stdout and "mediatools update --abandon" in result.stdout
    assert clone.calls() == []
    assert (clone.downloads / "mediatools-feature-x.tar.gz").exists()


def test_abandon_keeps_archive_and_branch(clone: Clone) -> None:
    """--abandon runs tools/release.sh --abandon; the archive stays, the hint switches away first."""
    result = clone.update("--abandon")
    assert result.returncode == 0, result.stdout + result.stderr
    assert clone.calls() == ["--abandon"]
    assert (clone.downloads / "mediatools-feature-x.tar.gz").exists()
    assert "git switch develop && git branch -D feature/x" in result.stdout


def test_nothing_to_resume(clone: Clone) -> None:
    """Without .git/release-state there is nothing to continue: exit 1, nothing called."""
    clone.state.unlink()
    result = clone.update("--resume")
    assert result.returncode == 1 and "nothing to continue" in result.stdout
    assert clone.calls() == []
