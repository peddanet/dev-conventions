"""Tests of the fork templates (templates/fork/, bundle v30, handover chapter 14).

The privacy scan of a fork reads only the shared and the project's lists, and with
``--own-since`` only our own work: the lines added since the merge base with the
upstream branch, and the messages and identities of the commits upstream does not
have. Each test builds an "upstream" history and a fork commit in a temporary
repository and points XDG_CONFIG_HOME at a temporary configuration, so the real
lists of the machine are never read.
"""
from __future__ import annotations

import os
import subprocess
from pathlib import Path

import pytest

FORK = Path(__file__).resolve().parent.parent / "templates" / "fork"
SCAN = FORK / "fork_privacy_scan.py"
NOREPLY = "1+demo@users.noreply.github.com"
UPSTREAM_MAIL = "author@example.org"
TERM = "zzprivatetermzz"


def git(repo: Path, *args: str, email: str = NOREPLY) -> str:
    """Run git in the test repository with a fixed identity; return its output."""
    env = {**os.environ, "GIT_AUTHOR_NAME": "demo", "GIT_AUTHOR_EMAIL": email,
           "GIT_COMMITTER_NAME": "demo", "GIT_COMMITTER_EMAIL": email}
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True,
                          text=True, env=env, timeout=300).stdout


def commit_file(repo: Path, name: str, text: str, email: str = NOREPLY, message: str = "change") -> None:
    """Write one file and commit it."""
    (repo / name).write_text(text, encoding="utf-8")
    git(repo, "add", "-A", email=email)
    git(repo, "commit", "-q", "-m", message, email=email)


@pytest.fixture(name="fork")
def fixture_fork(tmp_path: Path) -> Path:
    """Upstream history by a real address, the branch upstream/main, then a fork branch."""
    repo = tmp_path / "fork"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    commit_file(repo, "app.txt", f"line one\nupstream mentions {TERM}\n", email=UPSTREAM_MAIL,
                message=f"upstream work {TERM}")
    git(repo, "branch", "upstream/main")
    git(repo, "switch", "-q", "-c", "feature/demo")
    return repo


def config(tmp_path: Path, **deny: str) -> Path:
    """Write deny lists per tool (keyword = tool, '_' for '-'); return the configuration folder."""
    root = tmp_path / "config"
    for tool, terms in deny.items():
        folder = root / tool.replace("_", "-") / "privacy"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "denylist.txt").write_text(terms, encoding="utf-8")
    return root


def scan(repo: Path, conf: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Run the fork scan on a repository."""
    env = {k: v for k, v in os.environ.items() if k != "CI"}
    env["XDG_CONFIG_HOME"] = str(conf)
    return subprocess.run(["python3", str(SCAN), "--repo", str(repo), *args], capture_output=True,
                          text=True, env=env, check=False, timeout=300)


def test_upstream_files_and_identities_are_not_ours(fork: Path, tmp_path: Path) -> None:
    """A term and a real address in upstream's work do not fail the scan of our clean change."""
    commit_file(fork, "app.txt", f"line one\nupstream mentions {TERM}\nour line\n")
    done = scan(fork, config(tmp_path, dev_conventions=f"{TERM}\n"), "--own-since", "upstream/main",
                "--tool", "demo")
    assert done.returncode == 0, done.stdout + done.stderr
    assert "own changes since" in done.stdout


def test_term_in_an_added_line_fails(fork: Path, tmp_path: Path) -> None:
    """Our own added line is scanned, with the line number of the file."""
    commit_file(fork, "app.txt", f"line one\nupstream mentions {TERM}\nours {TERM}\n")
    done = scan(fork, config(tmp_path, dev_conventions=f"{TERM}\n"), "--own-since", "upstream/main",
                "--tool", "demo")
    assert done.returncode == 1
    assert f"app.txt:3: {TERM}" in done.stdout
    assert "app.txt:2:" not in done.stdout


def test_real_address_in_own_commit_fails(fork: Path, tmp_path: Path) -> None:
    """Our own commits must be no-reply, upstream's need not."""
    commit_file(fork, "new.txt", "clean\n", email="me@example.net")
    done = scan(fork, config(tmp_path, dev_conventions="unrelatedterm\n"), "--own-since", "upstream/main",
                "--tool", "demo")
    assert done.returncode == 1
    complaints = [line for line in done.stdout.splitlines() if "not a no-reply address" in line]
    # only our commit (author and committer), not upstream's
    assert len(complaints) == 2 and all("me@" not in line or "*" in line for line in complaints)
    assert "example.org" not in done.stdout


def test_only_shared_and_project_lists(fork: Path, tmp_path: Path) -> None:
    """--tool reads the shared and the project's lists, never those of other tools."""
    commit_file(fork, "new.txt", "uses otherterm here\n")
    conf = config(tmp_path, dev_conventions="unrelatedterm\n", other_tool="otherterm\n")
    assert scan(fork, conf, "--own-since", "upstream/main", "--tool", "demo").returncode == 0
    conf = config(tmp_path, dev_conventions="unrelatedterm\n", demo="otherterm\n")
    assert scan(fork, conf, "--own-since", "upstream/main", "--tool", "demo").returncode == 1


def test_orphan_branch_is_scanned_whole(tmp_path: Path) -> None:
    """A branch without common history (the gates branch) is scanned in full."""
    repo = tmp_path / "gates"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    commit_file(repo, "base.txt", "base\n")
    git(repo, "branch", "upstream/main")
    git(repo, "switch", "-q", "--orphan", "tooling/gates")
    commit_file(repo, "check.txt", f"mentions {TERM}\n")
    done = scan(repo, config(tmp_path, dev_conventions=f"{TERM}\n"), "--own-since", "upstream/main",
                "--tool", "demo")
    assert done.returncode == 1
    assert "no common history" in done.stdout


def test_wrong_usage() -> None:
    """An unknown option is refused with exit code 2."""
    done = subprocess.run(["python3", str(SCAN), "--nonsense"], capture_output=True, text=True,
                          check=False, timeout=300)
    assert done.returncode == 2


def test_hook_ignores_the_git_dir_of_the_push() -> None:
    """check.sh drops GIT_DIR and friends that a hook inherits (handover chapter 14, lessons)."""
    text = (FORK / "check.sh").read_text(encoding="utf-8")
    assert "unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_PREFIX" in text
    assert "PYTHONDONTWRITEBYTECODE=1" in text
