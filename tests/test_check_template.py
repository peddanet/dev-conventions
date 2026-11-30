"""Tests of templates/check.sh and templates/ci.yml (bundle)."""

from __future__ import annotations

import os
import pty
import re
import select
import shutil
import subprocess
import time
from pathlib import Path

import pytest

TEMPLATES = Path(__file__).resolve().parents[1] / "templates"
TOOLS = ("pycodestyle", "pylint", "mypy", "bandit", "pytest", "shellcheck")


def run(work: Path, env: dict[str, str], *args: str) -> subprocess.CompletedProcess[str]:
    """Run tools/check.sh in the project.

    Args:
        work: Project directory.
        env: Environment.
        *args: Arguments of check.sh.

    Returns:
        The finished process.
    """
    return subprocess.run(["tools/check.sh", *args], cwd=work, env=env, text=True,
                          capture_output=True, check=False, timeout=300)


@pytest.fixture(name="project")
def fixture_project(tmp_path: Path) -> tuple[Path, dict[str, str]]:
    """Create a git project with check.sh, output.sh and fake gate tools.

    Args:
        tmp_path: Temporary directory (fixture).

    Returns:
        Project directory and environment.
    """
    work, fake_bin = tmp_path / "work", tmp_path / "bin"
    (work / "tools").mkdir(parents=True)
    fake_bin.mkdir()
    shutil.copy2(TEMPLATES / "check.sh", work / "tools" / "check.sh")
    shutil.copy2(TEMPLATES.parent / "tools" / "output.sh", work / "tools" / "output.sh")
    shutil.copy2(TEMPLATES.parent / "tools" / "answers.sh", work / "tools" / "answers.sh")
    (work / "pyproject.toml").write_text('[project]\nname = "demo-tool"\n')
    (work / "tools" / "privacy_scan.py").write_text('print("privacy: no finding")\n')
    for tool in TOOLS:
        script = fake_bin / tool
        script.write_text(f'#!/bin/sh\necho "{tool} ran $*"\n'
                          f'[ "$FAIL" = "{tool}" ] && {{ echo "{tool}: finding"; exit 1; }}\nexit 0\n')
        script.chmod(0o755)
    real = shutil.which("python3")
    (fake_bin / "python3").write_text(  # NO_XDIST=1: pytest-xdist looks missing
        f'#!/bin/sh\n[ -n "$NO_XDIST" ] && [ "$2" = "import xdist" ] && exit 1\nexec {real} "$@"\n')
    (fake_bin / "python3").chmod(0o755)
    (tmp_path / "mods" / "xdist").mkdir(parents=True)
    (tmp_path / "mods" / "xdist" / "__init__.py").write_text("")
    env = dict(os.environ)
    for name in ("VIRTUAL_ENV", "CI", "CHECK_WORKERS", "TEST_WORKERS", "FORCE_COLOR", "XDG_CONFIG_HOME",
                 "RELEASE_WAIT_FILE"):
        env.pop(name, None)
    env.update(NO_COLOR="1", PATH=f"{fake_bin}{os.pathsep}{env['PATH']}", PYTHONPATH=str(tmp_path / "mods"),
               GIT_CONFIG_NOSYSTEM="1", HOME=str(tmp_path))
    subprocess.run(["git", "init", "-q"], cwd=work, check=True, timeout=300)
    subprocess.run(["git", "add", "-A"], cwd=work, check=True, timeout=300)
    return work, env


def test_all_gates_pass(project: tuple[Path, dict[str, str]]) -> None:
    """Seven stages, seven PASS lines, result DONE.

    Args:
        project: Prepared project (fixture).
    """
    done = run(*project)
    assert done.returncode == 0, done.stdout + done.stderr
    assert done.stdout.count("✔ PASS") == 7 and "[7/7] tests" in done.stdout
    assert "DONE  7 passed, 0 skipped" in done.stdout and "\x1b[" not in done.stdout


def test_fast_skips_tests(project: tuple[Path, dict[str, str]]) -> None:
    """--fast shows the tests gate as SKIP.

    Args:
        project: Prepared project (fixture).
    """
    done = run(*project, "--fast")
    assert done.returncode == 0 and "– SKIP  tests" in done.stdout and "pytest ran" not in done.stdout


def test_only_one_gate(project: tuple[Path, dict[str, str]]) -> None:
    """--only runs exactly that gate.

    Args:
        project: Prepared project (fixture).
    """
    done = run(*project, "--only", "lint")
    assert done.returncode == 0 and "[1/1] lint" in done.stdout and done.stdout.count("PASS") == 1


def test_failing_gate_stops(project: tuple[Path, dict[str, str]]) -> None:
    """The first red gate stops the run and shows its output.

    Args:
        project: Prepared project (fixture).
    """
    work, env = project
    stopped = run(work, env | {"FAIL": "pylint"})
    assert stopped.returncode == 1 and "✘ FAIL  lint" in stopped.stdout
    assert "pylint: finding" in stopped.stdout and "[5/7]" not in stopped.stdout
    assert "FAILED  gate lint" in stopped.stdout


@pytest.mark.parametrize("args", [("--only", "nope"), ("--bogus",)])
def test_wrong_usage(project: tuple[Path, dict[str, str]], args: tuple[str, ...]) -> None:
    """Unknown gate or argument: exit 2.

    Args:
        project: Prepared project (fixture).
        args: Wrong arguments.
    """
    assert run(*project, *args).returncode == 2


def test_output_library_required(project: tuple[Path, dict[str, str]]) -> None:
    """Without tools/output.sh check.sh stops with a hint.

    Args:
        project: Prepared project (fixture).
    """
    work, env = project
    (work / "tools" / "output.sh").unlink()
    stopped = run(work, env)
    assert stopped.returncode == 2 and "tools/output.sh is missing" in stopped.stderr


@pytest.mark.parametrize(("extra", "expected"), [
    ({"CHECK_WORKERS": "4"}, "pytest ran -q --cov=src --cov-branch --cov-fail-under=90 -n 4 --dist loadscope"),
    ({"CHECK_WORKERS": "0"}, "pytest ran -q --cov=src --cov-branch --cov-fail-under=90\n"),
    ({"CI": "true"}, f"-n {os.cpu_count()} --dist loadscope"),
    ({"CHECK_WORKERS": "4", "NO_XDIST": "1"}, "pytest-xdist is not installed"),
    ({"TEST_WORKERS": "3"}, "-n 3 --dist loadscope"),
    ({"TEST_WORKERS": "all"}, f"-n {os.cpu_count()} --dist loadscope"),
    ({"TEST_WORKERS": "1"}, "pytest ran -q --cov=src --cov-branch --cov-fail-under=90\n"),
])
def test_test_workers(project: tuple[Path, dict[str, str]], extra: dict[str, str], expected: str) -> None:
    """The tests run on several workers as configured; without pytest-xdist one after another.

    Args:
        project: Prepared project (fixture).
        extra: Additional environment variables.
        expected: Text the output must contain.
    """
    work, env = project
    done = run(work, env | extra, "--only", "tests")
    assert done.returncode == 0 and expected in done.stdout, done.stdout
    if "NO_XDIST" in extra:
        assert " -n " not in done.stdout


def test_workers_from_release_conf(project: tuple[Path, dict[str, str]]) -> None:
    """TEST_WORKERS from the user's file, overridden by the project's file and the environment.

    Args:
        project: Prepared project (fixture).
    """
    work, env = project
    conf = Path(env["HOME"]) / ".config"
    (conf / "dev-conventions").mkdir(parents=True)
    (conf / "dev-conventions" / "release.conf").write_text("TEST_WORKERS=5  # all projects\n")
    done = run(work, env, "--only", "tests")
    assert "-n 5 --dist loadscope" in done.stdout and "dev-conventions/release.conf:1" in done.stdout
    (conf / "demo-tool").mkdir()
    (conf / "demo-tool" / "release.conf").write_text("TEST_WORKERS=6\n")
    assert "-n 6 --dist loadscope" in run(work, env, "--only", "tests").stdout
    assert "-n 7 --dist loadscope" in run(work, env | {"TEST_WORKERS": "7"}, "--only", "tests").stdout
    (conf / "demo-tool" / "release.conf").write_text("TEST_WORKERS=many\n")
    wrong = run(work, env, "--only", "tests")
    assert wrong.returncode == 2 and "demo-tool/release.conf:1" in wrong.stderr


def test_question_waits_apart(project: tuple[Path, dict[str, str]], tmp_path: Path) -> None:
    """TEST_WORKERS=ask without a terminal takes the free threads and notes no waiting.

    Args:
        project: Prepared project (fixture).
        tmp_path: Temporary directory (fixture).
    """
    work, env = project
    wait = tmp_path / "wait"
    wait.write_text("")
    done = run(work, env | {"TEST_WORKERS": "ask", "RELEASE_WAIT_FILE": str(wait)}, "--only", "tests")
    assert done.returncode == 0 and "TEST_WORKERS=free" in done.stdout and wait.read_text() == ""


def test_free_threads_without_question(project: tuple[Path, dict[str, str]]) -> None:
    """Without a terminal check.sh takes the free threads and says how many, without asking.

    Args:
        project: Prepared project (fixture).
    """
    done = run(*project, "--only", "tests")
    assert done.returncode == 0 and "threads free (load" in done.stdout and "[Y/n]" not in done.stdout


def test_ci_has_one_step_per_gate() -> None:
    """templates/ci.yml runs every gate of check.sh as its own step, in order."""
    gates = re.search(r"^GATES=\((.*)\)$", (TEMPLATES / "check.sh").read_text(), re.M)
    assert gates
    ci = (TEMPLATES / "ci.yml").read_text()
    steps = re.findall(r'- name: "gate: (\w+)"\n\s+run: tools/check.sh --only (\w+)', ci)
    assert [name for name, _ in steps] == gates.group(1).split()
    assert all(name == only for name, only in steps)
    assert "name: gates (${{ matrix.python }})" in ci and '"3.12", "3.14"' in ci


def test_ci_gates_each_tree_once() -> None:
    """templates/ci.yml runs no extra gate runs: none on branch pushes, none on tags.

    The required checks run on the pull request; the merge result and the
    tag have the tree that run already tested, so a tag only gets the short
    release check (tag on main, tag = version).
    """
    ci = (TEMPLATES / "ci.yml").read_text()
    on = re.search(r"^on:\n((?:  .*\n)+)", ci, re.M)
    assert on
    triggers = on.group(1)
    assert "  pull_request:\n    branches: [main, develop]\n" in triggers
    assert "  push:\n    tags: [\"v*\"]\n" in triggers
    assert "branches" not in triggers.split("  push:")[1].split("\n  workflow_dispatch")[0]
    assert "  workflow_dispatch:" in triggers
    gates = ci.split("\n  gates:\n")[1].split("\n  release-check:\n")[0]
    release = ci.split("\n  release-check:\n")[1]
    assert "if: github.ref_type != 'tag'" in gates
    assert "if: github.ref_type == 'tag'" in release
    assert "tools/check.sh" not in release
    assert "cache: pip" in gates and "cache-dependency-path: pyproject.toml" in gates


def test_answer_in_a_terminal_is_noted_as_waiting(project: tuple[Path, dict[str, str]], tmp_path: Path) -> None:
    """TEST_WORKERS=ask in a terminal: the question is asked, its waiting time goes to RELEASE_WAIT_FILE.

    Args:
        project: Prepared project (fixture).
        tmp_path: Temporary directory (fixture).
    """
    if os.cpu_count() is None or os.cpu_count() - round(os.getloadavg()[0]) < 2:
        pytest.skip("needs two free threads to ask")
    work, env = project
    wait = tmp_path / "wait"
    wait.write_text("")
    pid, fd = pty.fork()
    if pid == 0:  # child
        os.chdir(work)
        os.execvpe("tools/check.sh", ["tools/check.sh", "--only", "tests"],
                   env | {"TEST_WORKERS": "ask", "RELEASE_WAIT_FILE": str(wait)})
    out, end, answered = b"", time.monotonic() + 60, False
    while time.monotonic() < end:
        ready, _, _ = select.select([fd], [], [], 0.1)
        if not ready:
            continue
        try:
            data = os.read(fd, 4096)
        except OSError:
            break
        if not data:
            break
        out += data
        if not answered and b"[Y/n]" in out:
            time.sleep(1.2)
            os.write(fd, b"n\n")
            answered = True
    os.waitpid(pid, 0)
    seconds, question = wait.read_text().strip().split("\t")
    assert question == "test workers" and int(seconds) >= 1
    assert b"--dist" not in out and b"TEST_WORKERS=1" in out


def skipped(done: subprocess.CompletedProcess[str]) -> set[str]:
    """Return the gates a run skipped because they passed before for the same tree.

    Args:
        done: The finished check.sh run.

    Returns:
        Names of the skipped gates.
    """
    return {line.split()[2] for line in done.stdout.splitlines()
            if "SKIP" in line and "passed before for this tree" in line}


def test_each_gate_once_per_tree(project: tuple[Path, dict[str, str]]) -> None:
    """A stop at a gate: the next run skips the gates that passed for the same tree; a change runs all.

    Args:
        project: Prepared project (fixture).
    """
    work, env = project
    stopped = run(work, env | {"FAIL": "mypy"})
    assert stopped.returncode == 1 and not skipped(stopped)
    again = run(work, env)
    assert again.returncode == 0, again.stdout
    assert skipped(again) == {"format", "lint"} and "pytest ran" in again.stdout
    assert "2 gate(s) passed before for this tree" in again.stdout
    third = run(work, env)
    assert skipped(third) == {"format", "lint", "types", "security", "tests"}
    assert "pytest ran" in run(work, env, "--only", "tests").stdout  # --only always runs
    assert not skipped(run(work, env | {"CHECK_FULL": "1"}))
    (work / "new.py").write_text("x = 1\n")
    assert not skipped(run(work, env))
