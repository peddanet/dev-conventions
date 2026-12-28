"""Tests of the fork templates (templates/fork/, bundle v30 to v34, handover chapter 14).

The privacy scan of a fork reads only the shared and the project's lists, and with
``--own-since`` only our own work: the lines added since the merge base with the
upstream branch, and the messages and identities of the commits upstream does not
have. Each test builds an "upstream" history and a fork commit in a temporary
repository and points XDG_CONFIG_HOME at a temporary configuration, so the real
lists of the machine are never read.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from collections.abc import Callable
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


WORD = "to" + "p"   # one of the two words of the wording rule, built from pieces (chapter 10)


def test_wording_rule_on_own_lines_only(fork: Path, tmp_path: Path) -> None:
    """A bare ambiguous word fails in our added line, not in upstream's line or a joined word (v31)."""
    commit_file(fork, "app.txt", f"line one\nupstream mentions {TERM}\nthe {WORD}level window\n")
    (fork / "old.txt").write_text(f"upstream says {WORD}\n", encoding="utf-8")
    git(fork, "switch", "-q", "upstream/main")
    commit_file(fork, "old.txt", f"upstream says {WORD}\n", email=UPSTREAM_MAIL)
    git(fork, "switch", "-q", "feature/demo")
    git(fork, "rebase", "-q", "upstream/main")
    conf = config(tmp_path, dev_conventions="unrelatedterm\n")
    assert scan(fork, conf, "--own-since", "upstream/main", "--tool", "demo").returncode == 0
    commit_file(fork, "app.txt", f"line one\nupstream mentions {TERM}\nthe {WORD}level window\nat the {WORD}\n")
    done = scan(fork, conf, "--own-since", "upstream/main", "--tool", "demo")
    assert done.returncode == 1
    assert f"app.txt:4: wording rule: bare '{WORD}'" in done.stdout
    assert "old.txt" not in done.stdout


def test_wording_rule_in_own_commit_message(fork: Path, tmp_path: Path) -> None:
    """Our commit message is held to the wording rule as well (v31)."""
    commit_file(fork, "new.txt", "clean\n", message=f"Move the bar to the {WORD}-edge")
    done = scan(fork, config(tmp_path, dev_conventions="unrelatedterm\n"), "--own-since", "upstream/main",
                "--tool", "demo")
    assert done.returncode == 1
    assert "commit messages" in done.stdout and "wording rule" in done.stdout


OWN = FORK / "own_gates.py"
UPSTREAM_PY = "import os\nimport sys\n\n\ndef old( x ):\n    return x+1\n"


def own_gates(repo: Path, gate: str) -> subprocess.CompletedProcess[str]:
    """Run own_gates.py with the checkers of the Python that runs the tests."""
    env = {**os.environ, "PATH": f"{Path(sys.executable).parent}{os.pathsep}{os.environ.get('PATH', '')}"}
    return subprocess.run(["python3", str(OWN), gate, "--repo", str(repo), "--since", "upstream/main"],
                          capture_output=True, text=True, env=env, check=False, timeout=300)


@pytest.fixture(name="pyfork")
def fixture_pyfork(tmp_path: Path) -> Path:
    """Upstream Python code with findings of every checker, then a fork branch."""
    repo = tmp_path / "pyfork"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    commit_file(repo, "lib.py", UPSTREAM_PY, email=UPSTREAM_MAIL)
    git(repo, "branch", "upstream/main")
    git(repo, "switch", "-q", "-c", "feature/demo")
    return repo


GOOD = '\n\ndef add(value: int) -> int:\n    """Return the value plus one."""\n    return value + 1\n'


@pytest.mark.parametrize("gate", ["format", "lint", "types", "security"])
def test_own_gates_ignore_upstream_lines(pyfork: Path, gate: str) -> None:
    """Our clean lines pass although upstream's lines of the same file have findings (v31)."""
    commit_file(pyfork, "lib.py", UPSTREAM_PY + GOOD)
    done = own_gates(pyfork, gate)
    assert done.returncode == 0, done.stdout + done.stderr
    assert "no finding" in done.stdout.splitlines()[-1]


def test_own_gates_find_our_lines(pyfork: Path) -> None:
    """A long line and a type error we added fail, with the line number of the file (v31)."""
    long_line = "    return value + " + " + ".join(["1"] * 60) + "\n"
    commit_file(pyfork, "lib.py", UPSTREAM_PY + GOOD.replace("    return value + 1\n", long_line))
    done = own_gates(pyfork, "format")
    assert done.returncode == 1 and "lib.py:11: pycodestyle: E501" in done.stdout
    commit_file(pyfork, "lib.py", UPSTREAM_PY + GOOD.replace("return value + 1", 'return value + "1"'))
    done = own_gates(pyfork, "types")
    assert done.returncode == 1 and "lib.py:11: mypy:" in done.stdout


def test_own_gates_check_a_new_file_whole(pyfork: Path) -> None:
    """A file we created consists of our lines only (v31)."""
    commit_file(pyfork, "new.py", "import os\n")
    done = own_gates(pyfork, "lint")
    assert done.returncode == 1 and "new.py:1: pylint:" in done.stdout


def test_own_gates_nothing_of_ours_and_usage(pyfork: Path) -> None:
    """Without own Python changes the gate says so; a wrong gate name is refused (v31)."""
    commit_file(pyfork, "notes.txt", "text\n")
    done = own_gates(pyfork, "lint")
    assert done.returncode == 0 and "nothing to check" in done.stdout
    assert own_gates(pyfork, "nonsense").returncode == 2


def test_check_sh_without_upstream_checks(pyfork: Path) -> None:
    """check.sh with UPSTREAM_CHECKS=no: lint on our lines, tests skipped without a command (v31)."""
    gates = pyfork.parent / "gates"
    git(pyfork, "worktree", "add", "-q", "--orphan", "-b", "tooling/gates", str(gates))
    for name, target in (("check.sh", "check.sh"), ("own_gates.py", "own_gates.py")):
        (gates / target).write_bytes((FORK / name).read_bytes())
        (gates / target).chmod(0o755)
    (gates / "output.sh").write_bytes((FORK.parent.parent / "tools" / "output.sh").read_bytes())
    commit_file(pyfork, "lib.py", UPSTREAM_PY + GOOD)
    env = {**os.environ, "UPSTREAM_CHECKS": "no", "FORK_MARKER": "lib.py", "NO_COLOR": "1",
           "PATH": f"{Path(sys.executable).parent}{os.pathsep}{os.environ.get('PATH', '')}"}
    env.pop("CI", None)
    run = [str(gates / "check.sh"), "--only"]
    done = subprocess.run([*run, "lint"], capture_output=True, text=True, env=env, check=False, timeout=300)
    assert done.returncode == 0, done.stdout + done.stderr
    assert "pylint · own lines" in done.stdout
    done = subprocess.run([*run, "tests"], capture_output=True, text=True, env=env, check=False, timeout=300)
    assert done.returncode == 0 and "SKIP" in done.stdout and "the project has no tests" in done.stdout
    env["UPSTREAM_CHECKS"] = "maybe"
    done = subprocess.run([*run, "lint"], capture_output=True, text=True, env=env, check=False, timeout=300)
    assert done.returncode == 2


LOG = "2026-12-27T10:00:00.000000Z  WARN demo::verifier: Error loading CA root certificate: Permission denied"
FAKE_CARGO = """#!/usr/bin/env bash
# fake "cargo audit --json --file LOCKFILE": the lock file of the test is the answer
echo "fake cargo: message on standard error" >&2
[[ "$*" == *--json* ]] || { echo "human readable report"; exit 1; }
cat "${@: -1}"
exit 1
"""


def audit_answer(*ids: str, before: str = "", after: str = "") -> str:
    """Return what the fake cargo audit prints: a report with these advisories, log lines around it."""
    found = [{"advisory": {"id": name}, "package": {"name": "demo", "version": "1.0.0"}} for name in ids]
    return before + json.dumps({"database": {}, "vulnerabilities": {"list": found}}) + "\n" + after


@pytest.fixture(name="security")
def fixture_security(tmp_path: Path) -> Callable[[str, str], subprocess.CompletedProcess[str]]:
    """Return a function that runs the gate "security" of check.sh on two answers of cargo audit."""
    repo, gates, tools = tmp_path / "rustfork", tmp_path / "gates", tmp_path / "bin"
    repo.mkdir()
    tools.mkdir()
    for name in ("cargo", "cargo-audit"):
        (tools / name).write_text(FAKE_CARGO, encoding="utf-8")
        (tools / name).chmod(0o755)

    def run(upstream: str, ours: str) -> subprocess.CompletedProcess[str]:
        git(repo, "init", "-q", "-b", "main")
        (repo / "Cargo.toml").write_text("[package]\n", encoding="utf-8")
        commit_file(repo, "Cargo.lock", upstream, email=UPSTREAM_MAIL)
        git(repo, "branch", "upstream/main")
        git(repo, "switch", "-q", "-c", "feature/demo")
        (repo / "Cargo.lock").write_text(ours, encoding="utf-8")
        git(repo, "worktree", "add", "-q", "--orphan", "-b", "tooling/gates", str(gates))
        for source in (FORK / "check.sh", FORK.parent.parent / "tools" / "output.sh"):
            (gates / source.name).write_bytes(source.read_bytes())
        env = {**os.environ, "NO_COLOR": "1", "PATH": f"{tools}{os.pathsep}{os.environ.get('PATH', '')}"}
        env.pop("CI", None)
        return subprocess.run(["bash", str(gates / "check.sh"), "--only", "security"], capture_output=True,
                              text=True, env=env, check=False, timeout=300)
    return run


@pytest.mark.parametrize("before, after", [
    ("", ""), (LOG + "\n", ""), ("", LOG + "\n"), (LOG + "\n" + '{"level": "warn"}\n{broken\n', LOG + "\n")])
def test_log_lines_around_the_report(security: Callable[..., subprocess.CompletedProcess[str]],
                                     before: str, after: str) -> None:
    """Log lines before or after the JSON report do not break the security gate (v34)."""
    done = security(audit_answer("RUSTSEC-0000-0001"),
                    audit_answer("RUSTSEC-0000-0001", before=before, after=after))
    assert done.returncode == 0, done.stdout + done.stderr
    assert "no new advisory (1 inherited)" in done.stdout
    assert "inherited from upstream: RUSTSEC-0000-0001" in done.stdout


def test_new_advisory_behind_a_log_line_fails(security: Callable[..., subprocess.CompletedProcess[str]]) -> None:
    """Skipping the log lines never hides an advisory of our own (v34)."""
    done = security(audit_answer("RUSTSEC-0000-0001"),
                    audit_answer("RUSTSEC-0000-0001", "RUSTSEC-0000-0002", before=LOG + "\n"))
    assert done.returncode == 1
    assert "new advisories: 1" in done.stdout


@pytest.mark.parametrize("answer", [LOG + "\n", "", '{"settings": {}}\n'])
def test_unreadable_report_fails_and_is_shown(security: Callable[..., subprocess.CompletedProcess[str]],
                                              answer: str) -> None:
    """Without a report the gate fails and shows what the tool printed, no Python traceback (v34)."""
    done = security(audit_answer(), answer)
    assert done.returncode == 1
    assert "no readable JSON report with 'vulnerabilities' from: cargo audit --json" in done.stdout
    assert answer.strip() in done.stdout and "message on standard error" in done.stdout
    assert "Traceback" not in done.stdout + done.stderr


@pytest.mark.parametrize("gate, name, text", [
    ("types", "mypy.ini", "[mypy]\nplugins = not_installed_plugin\n"),
    ("format", "setup.cfg", "[pycodestyle]\nmax-line-length = wrong\n")])
def test_own_gates_fail_when_the_checker_stopped(pyfork: Path, gate: str, name: str, text: str) -> None:
    """A checker stopped by a broken configuration file is no clean result (v34)."""
    commit_file(pyfork, name, text)
    commit_file(pyfork, "lib.py", UPSTREAM_PY + GOOD)
    done = own_gates(pyfork, gate)
    assert done.returncode == 2, done.stdout + done.stderr
    assert "could not check (exit" in done.stdout.splitlines()[-1]
    assert "not_installed_plugin" in done.stdout or "ValueError" in done.stdout
