"""Tests of the release tools: tools/release.sh and tools/same-code.sh (generic)."""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parents[1] / "tools"
TIMEOUT = 300   # seconds per child process: a hanging script fails the test instead of the run
CHANGELOG = """# Changelog

## [Unreleased]

## [1.1.0] - 2026-11-20
"""


@pytest.fixture(name="home")
def fixture_home(tmp_path: Path) -> Path:
    """Provide an empty home directory for git and the fake installer.

    Args:
        tmp_path: Temporary directory (fixture).

    Returns:
        The home directory.
    """
    home = tmp_path / "home"
    home.mkdir()
    return home


def git_env(home: Path) -> dict[str, str]:
    """Build an environment with a fixed git identity.

    Args:
        home: Temporary home directory.

    Returns:
        Environment variables.
    """
    # the tests answer every question themselves: all answers "ask" (tools/answers.sh)
    (home / "xdg" / "dev-conventions").mkdir(parents=True, exist_ok=True)
    (home / "xdg" / "dev-conventions" / "release.conf").write_text(
        "RELEASE_NOW=ask\nMERGE_ONLY=ask\nPUBLISH=ask\nINSTALL=ask\n")
    env = dict(os.environ)
    for name in ("TEST_WORKERS", "CHECK_WORKERS", "RELEASE_WAIT_FILE"):
        env.pop(name, None)
    env.update(HOME=str(home), GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.org",
               GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.org",
               GIT_CONFIG_NOSYSTEM="1", NO_COLOR="1", CHECK_CMD="true",
               XDG_CONFIG_HOME=str(home / "xdg"))
    return env


def sh(cwd: Path, env: dict[str, str], *args: str, stdin: str = "",
       check: bool = True) -> subprocess.CompletedProcess[str]:
    """Run a command in a directory.

    Args:
        cwd: Working directory.
        env: Environment.
        *args: Command line.
        stdin: Text for standard input.
        check: Raise on a non-zero exit code.

    Returns:
        The finished process.
    """
    return subprocess.run(list(args), cwd=cwd, env=env, input=stdin, text=True,
                          capture_output=True, check=check, timeout=TIMEOUT)


@pytest.fixture(name="repo")
def fixture_repo(tmp_path: Path, home: Path) -> tuple[Path, dict[str, str]]:
    """Create a clone with main, develop and tag v1.1.0 pushed to a bare origin.

    Args:
        tmp_path: Temporary directory (fixture).
        home: Temporary home directory (fixture).

    Returns:
        Clone directory and environment.
    """
    env = git_env(home)
    origin, work = tmp_path / "origin.git", tmp_path / "work"
    sh(tmp_path, env, "git", "init", "-q", "--bare", "-b", "main", str(origin))
    sh(tmp_path, env, "git", "clone", "-q", str(origin), str(work))
    (work / "src" / "demo_tool").mkdir(parents=True)
    (work / "src" / "demo_tool" / "__init__.py").write_text('__version__ = "1.1.0"\n')
    (work / "CHANGELOG.md").write_text(CHANGELOG)
    (work / "pyproject.toml").write_text('[project]\nname = "demo-tool"\n'
                                         '[tool.setuptools.dynamic]\n'
                                         'version = { attr = "demo_tool.__version__" }\n')
    (work / "tools").mkdir()
    for name in ("release.sh", "same-code.sh", "output.sh", "answers.sh"):
        shutil.copy2(TOOLS / name, work / "tools" / name)
    fake = tmp_path / "fake-install.sh"
    fake.write_text('#!/bin/sh\nmkdir -p "$HOME/.local/bin"\necho "$1" > installed\n'
                    'printf \'#!/bin/sh\\necho "demo-tool %s installed"\\n\' "$1"'
                    ' > "$HOME/.local/bin/demo-tool"\n'
                    'chmod +x "$HOME/.local/bin/demo-tool"\n')
    fake.chmod(0o755)
    env["INSTALL_CMD"] = str(fake)
    (work / ".gitignore").write_text("installed\n")
    for command in (["git", "switch", "-q", "-c", "main"], ["git", "add", "-A"],
                    ["git", "commit", "-qm", "1.1.0"], ["git", "tag", "-a", "v1.1.0", "-m", "x"],
                    ["git", "branch", "develop"],
                    ["git", "push", "-q", "origin", "main", "develop", "v1.1.0"]):
        sh(work, env, *command)
    return work, env


# pylint: disable-next=too-many-arguments
def commit(work: Path, env: dict[str, str], branch: str, start: str, name: str,
           *, note: str | None = "something") -> None:
    """Create a branch with one new file and, optionally, a changelog line.

    Args:
        work: Clone directory.
        env: Environment.
        branch: New branch.
        start: Branch or commit it starts from.
        name: File to create.
        note: Line under "## [Unreleased]", or None for no changelog change.
    """
    sh(work, env, "git", "switch", "-q", "-c", branch, start)
    (work / name).write_text(name + "\n")
    if note is not None:
        text = (work / "CHANGELOG.md").read_text()
        (work / "CHANGELOG.md").write_text(
            text.replace("## [Unreleased]\n", f"## [Unreleased]\n\n- {note}\n", 1))
    sh(work, env, "git", "add", "-A")
    sh(work, env, "git", "commit", "-qm", name)


def release(work: Path, env: dict[str, str], *args: str, stdin: str = "",
            check: bool = True) -> subprocess.CompletedProcess[str]:
    """Run tools/release.sh.

    Args:
        work: Clone directory.
        env: Environment.
        *args: Arguments of the script.
        stdin: Answers to the questions, one per line.
        check: Raise on a non-zero exit code.

    Returns:
        The finished process.
    """
    return sh(work, env, "tools/release.sh", *args, stdin=stdin, check=check)


def remote_tags(work: Path, env: dict[str, str]) -> str:
    """List the tags on origin.

    Args:
        work: Clone directory.
        env: Environment.

    Returns:
        Output of git ls-remote.
    """
    return sh(work, env, "git", "ls-remote", "--tags", "origin").stdout


def test_feature_merged_and_collected(repo: tuple[Path, dict[str, str]]) -> None:
    """A feature is rebased and merged --no-ff into develop; 'n' collects it locally.

    Args:
        repo: Prepared clone (fixture).
    """
    work, env = repo
    commit(work, env, "feature/a", "develop", "a.txt")
    sh(work, env, "git", "switch", "-q", "develop")
    (work / "d.txt").write_text("d\n")
    sh(work, env, "git", "add", "-A")
    sh(work, env, "git", "commit", "-qm", "develop moved on")
    sh(work, env, "git", "switch", "-q", "feature/a")
    done = release(work, env, stdin="n\nn\n")
    assert "is merged into develop" in done.stdout and "Not pushed" in done.stdout
    assert sh(work, env, "git", "rev-parse", "--abbrev-ref", "HEAD").stdout.strip() == "develop"
    parents = sh(work, env, "git", "log", "-1", "--format=%P").stdout.split()
    assert len(parents) == 2  # merge commit, no fast forward
    rebased = sh(work, env, "git", "merge-base", "--is-ancestor", "HEAD^1", "feature/a",
                 check=False)
    assert rebased.returncode == 0  # feature/a was rebased onto develop
    assert "v1.2.0" not in sh(work, env, "git", "tag").stdout
    assert sh(work, env, "git", "rev-parse", "origin/develop").stdout != \
        sh(work, env, "git", "rev-parse", "develop").stdout


def test_feature_push_develop_only(repo: tuple[Path, dict[str, str]]) -> None:
    """Without a release, answering 'j' to the second question pushes develop only.

    Args:
        repo: Prepared clone (fixture).
    """
    work, env = repo
    commit(work, env, "feature/a", "develop", "a.txt")
    release(work, env, stdin="n\nj\n")
    assert sh(work, env, "git", "rev-parse", "origin/develop").stdout == \
        sh(work, env, "git", "rev-parse", "develop").stdout
    assert "v1.2.0" not in remote_tags(work, env)


def test_no_install_question_without_install_sh(repo: tuple[Path, dict[str, str]]) -> None:
    """A project without ./install.sh gets no install question, only a note (bundle v28).

    Args:
        repo: Prepared clone (fixture).
    """
    work, env = repo
    env = {key: value for key, value in env.items() if key != "INSTALL_CMD"}
    commit(work, env, "feature/a", "develop", "a.txt")
    done = release(work, env, "minor", "-m", "No installer", "--yes")
    assert "this project has no ./install.sh - nothing to install" in done.stdout
    assert "Install later" not in done.stdout and "Install v1.2.0 now" not in done.stdout


def test_feature_then_release_and_install(repo: tuple[Path, dict[str, str]]) -> None:
    """Two collected features are released as minor with message, pushed and installed.

    Args:
        repo: Prepared clone (fixture).
    """
    work, env = repo
    commit(work, env, "feature/a", "develop", "a.txt")
    release(work, env, stdin="n\nn\n")
    commit(work, env, "feature/b", "develop", "b.txt", note="more")
    done = release(work, env, stdin="j\n\nTwo features\nj\nj\n")
    assert "Release: v1.1.0 -> v1.2.0 from develop - Two features" in done.stdout
    assert "Bit-identical: YES" in done.stdout
    assert "demo-tool v1.2.0 installed" in done.stdout
    assert (work / "installed").read_text() == "v1.2.0\n"
    assert "refs/tags/v1.2.0" in remote_tags(work, env)
    note = sh(work, env, "git", "tag", "-l", "--format=%(contents:subject)", "v1.2.0").stdout
    assert note.strip() == "demo-tool 1.2.0: Two features"
    subject = sh(work, env, "git", "log", "-1", "--format=%s", "main").stdout
    assert subject.strip() == "demo-tool 1.2.0: Two features"
    assert '"1.2.0"' in (work / "src/demo_tool/__init__.py").read_text()
    changelog = (work / "CHANGELOG.md").read_text()
    assert "## [Unreleased]\n\n## [1.2.0] - " in changelog and "- more" in changelog
    assert sh(work, env, "tools/same-code.sh", "origin/main", "origin/develop",
              "v1.2.0").returncode == 0


@pytest.mark.parametrize("args,expected", [(("patch",), "v1.1.1"), (("major",), "v2.0.0"),
                                           ((), "v1.2.0")])
def test_develop_non_interactive(repo: tuple[Path, dict[str, str]], args: tuple[str, ...],
                                 expected: str) -> None:
    """--yes with -m releases from develop without questions; minor is the default.

    Args:
        repo: Prepared clone (fixture).
        args: Version part, if any (parameter).
        expected: Expected tag (parameter).
    """
    work, env = repo
    commit(work, env, "feature/a", "develop", "a.txt")
    release(work, env, stdin="n\nn\n")
    done = release(work, env, *args, "-m", "New", "--yes", stdin="")
    assert f"-> {expected} from develop" in done.stdout
    assert f"refs/tags/{expected}" in remote_tags(work, env)


def test_feature_with_part_releases_at_once(repo: tuple[Path, dict[str, str]]) -> None:
    """A part on the command line answers 'Build the release now?'; 'n' keeps it local.

    Args:
        repo: Prepared clone (fixture).
    """
    work, env = repo
    commit(work, env, "feature/a", "develop", "a.txt")
    done = release(work, env, "minor", "-m", "At once", stdin="n\n")
    assert "-> v1.2.0" in done.stdout and "Not pushed" in done.stdout
    assert "v1.2.0" in sh(work, env, "git", "tag").stdout
    assert "v1.2.0" not in remote_tags(work, env)


def test_hotfix_while_develop_collects(repo: tuple[Path, dict[str, str]]) -> None:
    """A hotfix from main goes into main and develop; develop keeps its features.

    Args:
        repo: Prepared clone (fixture).
    """
    work, env = repo
    commit(work, env, "feature/a", "develop", "a.txt", note=None)
    release(work, env, stdin="n\nn\n")
    commit(work, env, "hotfix/x", "main", "fix.txt", note="fixed")
    done = release(work, env, "-m", "Urgent", stdin="j\nn\n")
    assert "-> v1.1.1 from hotfix/x" in done.stdout
    assert "develop also holds the features" in done.stdout
    assert "refs/tags/v1.1.1" in remote_tags(work, env)
    for name in ("a.txt", "fix.txt"):
        sh(work, env, "git", "cat-file", "-e", f"origin/develop:{name}")
    assert sh(work, env, "git", "cat-file", "-e", "v1.1.1:a.txt", check=False).returncode != 0


def test_hotfix_conflict_with_develop(repo: tuple[Path, dict[str, str]]) -> None:
    """If main cannot be merged into develop, main and the tag stay local and ready.

    Args:
        repo: Prepared clone (fixture).
    """
    work, env = repo
    commit(work, env, "feature/a", "develop", "a.txt", note="feature")
    release(work, env, stdin="n\nn\n")
    commit(work, env, "hotfix/x", "main", "fix.txt", note="fixed")
    stopped = release(work, env, "-m", "Urgent", check=False)
    assert "merging main into develop has conflicts" in stopped.stderr
    assert "v1.1.1" in sh(work, env, "git", "tag").stdout
    assert "v1.1.1" not in remote_tags(work, env)
    assert not sh(work, env, "git", "status", "--porcelain").stdout


def test_hotfix_refusals(repo: tuple[Path, dict[str, str]]) -> None:
    """A hotfix is always a patch and must not carry unreleased develop commits.

    Args:
        repo: Prepared clone (fixture).
    """
    work, env = repo
    commit(work, env, "feature/a", "develop", "a.txt")
    release(work, env, stdin="n\nn\n")
    commit(work, env, "hotfix/x", "develop", "fix.txt", note=None)
    assert "always a patch" in release(work, env, "minor", check=False).stderr
    wrong = release(work, env, "-m", "x", check=False)
    assert "must start from main" in wrong.stderr
    assert "v1.1.1" not in sh(work, env, "git", "tag").stdout


def test_release_refusals(repo: tuple[Path, dict[str, str]]) -> None:
    """Wrong usage, main, other branches, dirty tree, empty changelog stop the script.

    Args:
        repo: Prepared clone (fixture).
    """
    work, env = repo
    assert "usage" in release(work, env, "huge", check=False).stderr
    assert "Usage" in release(work, env, "--help").stdout
    assert "needs the release message" in release(work, env, "--yes", check=False).stderr
    assert "main only receives" in release(work, env, check=False).stderr
    sh(work, env, "git", "switch", "-q", "-c", "topic")
    assert "expected feature" in release(work, env, check=False).stderr
    sh(work, env, "git", "switch", "-q", "develop")
    assert "nothing to release" in release(work, env, check=False).stderr
    (work / "dirty.txt").write_text("x")
    assert "uncommitted" in release(work, env, check=False).stderr
    (work / "dirty.txt").unlink()
    commit(work, env, "feature/a", "develop", "a.txt", note=None)
    empty = release(work, env, "-m", "x", "--yes", check=False)
    assert "nothing under" in empty.stderr
    assert sh(work, env, "git", "rev-parse", "--abbrev-ref", "HEAD").stdout.strip() == "develop"


def test_empty_message_refused(repo: tuple[Path, dict[str, str]]) -> None:
    """Without a release message nothing is released.

    Args:
        repo: Prepared clone (fixture).
    """
    work, env = repo
    commit(work, env, "feature/a", "develop", "a.txt")
    stopped = release(work, env, stdin="j\n\n\n", check=False)
    assert "release message is empty" in stopped.stderr
    assert "v1.2.0" not in sh(work, env, "git", "tag").stdout


def test_gates_run_before_merging(repo: tuple[Path, dict[str, str]]) -> None:
    """Failing gates leave develop untouched on a feature and release nothing on develop.

    Args:
        repo: Prepared clone (fixture).
    """
    work, env = repo
    failing = env | {"CHECK_CMD": "false"}
    commit(work, env, "feature/a", "develop", "a.txt")
    before = sh(work, env, "git", "rev-parse", "develop").stdout
    stopped = release(work, failing, check=False)
    assert "develop is unchanged" in stopped.stderr
    assert sh(work, env, "git", "rev-parse", "develop").stdout == before
    release(work, env, stdin="n\nn\n")
    stopped = release(work, failing, "-m", "x", "--yes", check=False)
    assert "nothing was released" in stopped.stderr
    assert '"1.1.0"' in (work / "src/demo_tool/__init__.py").read_text()
    assert "v1.2.0" not in sh(work, env, "git", "tag").stdout
    assert not sh(work, env, "git", "status", "--porcelain").stdout


def test_rebase_conflict_changes_nothing(repo: tuple[Path, dict[str, str]]) -> None:
    """A feature that conflicts with develop is left as it was.

    Args:
        repo: Prepared clone (fixture).
    """
    work, env = repo
    commit(work, env, "feature/a", "develop", "same.txt")
    commit(work, env, "feature/b", "develop", "same.txt", note="other")
    (work / "same.txt").write_text("different\n")
    sh(work, env, "git", "commit", "-qam", "conflict")
    release(work, env, stdin="n\nn\n")
    sh(work, env, "git", "switch", "-q", "feature/a")
    head = sh(work, env, "git", "rev-parse", "HEAD").stdout
    stopped = release(work, env, check=False)
    assert "has conflicts - nothing changed" in stopped.stderr
    assert sh(work, env, "git", "rev-parse", "HEAD").stdout == head
    assert not sh(work, env, "git", "status", "--porcelain").stdout


def test_same_code_yes_no(repo: tuple[Path, dict[str, str]]) -> None:
    """YES for identical trees, NO with a file list otherwise, 2 for bad usage.

    Args:
        repo: Prepared clone (fixture).
    """
    work, env = repo
    assert "Bit-identical: YES" in sh(work, env, "tools/same-code.sh", "main", "develop").stdout
    commit(work, env, "hotfix/x", "develop", "fix.txt")
    other = sh(work, env, "tools/same-code.sh", "main", "hotfix/x", check=False)
    assert other.returncode == 1 and "NO -" in other.stdout and "fix.txt" in other.stdout
    assert sh(work, env, "tools/same-code.sh", "main", check=False).returncode == 2
    assert sh(work, env, "tools/same-code.sh", "main", "nope", check=False).returncode == 2


def test_result_block_and_output_library(repo: tuple[Path, dict[str, str]]) -> None:
    """A release ends with DONE, a stop with FAILED; without tools/output.sh nothing starts.

    Args:
        repo: Prepared clone (fixture).
    """
    work, env = repo
    commit(work, env, "feature/a", "develop", "a.txt")
    done = release(work, env, "minor", "-m", "New", "--yes")
    assert "══ Result" in done.stdout and "DONE  v1.2.0 released and on origin" in done.stdout
    stopped = release(work, env, check=False)
    assert "FAILED" in stopped.stdout and "✘ release.sh:" in stopped.stderr
    assert "══ Result" not in release(work, env, "--help").stdout
    (work / "tools" / "output.sh").unlink()
    missing = release(work, env, "--help", check=False)
    assert missing.returncode == 2 and "tools/output.sh is missing" in missing.stderr


def test_answers_given_in_advance(repo: tuple[Path, dict[str, str]]) -> None:
    """Defaults, the user's file and an option answer the questions; only PUBLISH is asked.

    Args:
        repo: Prepared clone (fixture).
    """
    work, env = repo
    conf = Path(env["XDG_CONFIG_HOME"]) / "dev-conventions" / "release.conf"
    conf.write_text("# defaults of this user\nPUBLISH=ask\n")
    commit(work, env, "feature/a", "develop", "a.txt")
    done = release(work, env, "minor", "-m", "New", "--install=no", stdin="y\n")
    assert "answers: RELEASE_NOW=yes  MERGE_ONLY=yes  PUBLISH=ask (" in done.stdout
    assert "INSTALL=no (option)" in done.stdout
    assert "(given: INSTALL=no, option)" in done.stdout and not (work / "installed").exists()
    assert "v1.2.0" in remote_tags(work, env)
    conf.write_text("INSTALL=later\n")
    wrong = release(work, env, "patch", "-m", "x", check=False)
    assert wrong.returncode == 2 and "release.conf:1: 'INSTALL=later'" in wrong.stderr


def test_failed_push_is_resumed(repo: tuple[Path, dict[str, str]]) -> None:
    """The push fails: build and tag stay, a new run is refused, --resume pushes and installs.

    Args:
        repo: Prepared clone (fixture).
    """
    work, env = repo
    origin = Path(sh(work, env, "git", "remote", "get-url", "origin").stdout.strip())
    hook = origin / "hooks" / "pre-receive"
    hook.write_text(f'#!/bin/sh\n[ -f "{origin}/refuse" ] && {{ echo "refused" >&2; exit 1; }}\nexit 0\n')
    hook.chmod(0o755)
    (origin / "refuse").write_text("")
    commit(work, env, "feature/a", "develop", "a.txt")
    stopped = release(work, env, "minor", "-m", "New", "--yes", check=False)
    assert stopped.returncode != 0 and "tools/release.sh --resume" in stopped.stdout
    assert "v1.2.0" in sh(work, env, "git", "tag").stdout and "v1.2.0" not in remote_tags(work, env)
    refused = release(work, env, "minor", "-m", "x", "--yes", check=False)
    assert refused.returncode == 1 and "stopped at the push of v1.2.0" in refused.stderr
    (origin / "refuse").unlink()
    done = release(work, env, "--resume", "--yes")
    assert "Resume v1.2.0 at: the push" in done.stdout and "v1.2.0" in remote_tags(work, env)
    assert (work / "installed").read_text().strip() == "v1.2.0"
    assert not (work / ".git" / "release-state").exists()


def test_abandon_undoes_the_local_release(repo: tuple[Path, dict[str, str]]) -> None:
    """--abandon after a failed push: main, develop and the tag as on origin.

    Args:
        repo: Prepared clone (fixture).
    """
    work, env = repo
    origin = Path(sh(work, env, "git", "remote", "get-url", "origin").stdout.strip())
    (origin / "hooks" / "pre-receive").write_text("#!/bin/sh\nexit 1\n")
    (origin / "hooks" / "pre-receive").chmod(0o755)
    commit(work, env, "feature/a", "develop", "a.txt")
    release(work, env, "minor", "-m", "New", "--yes", check=False)
    release(work, env, "--abandon")
    for branch in ("main", "develop"):
        assert sh(work, env, "git", "rev-parse", branch).stdout == sh(
            work, env, "git", "rev-parse", f"origin/{branch}").stdout
    assert sh(work, env, "git", "tag", "--list", "v1.2.0").stdout == ""


def fake_review(tmp_path: Path, env: dict[str, str]) -> Path:
    """Install a fake tools/review.sh that only notes its arguments (bundle v29).

    Args:
        tmp_path: Temporary directory.
        env: Environment, gets REVIEW_CMD.

    Returns:
        The file that receives one line per call.
    """
    calls = tmp_path / "review-calls"
    fake = tmp_path / "fake-review.sh"
    fake.write_text(f'#!/bin/sh\necho "$1 $2" >> "{calls}"\n')
    fake.chmod(0o755)
    env["REVIEW_CMD"] = str(fake)
    return calls


def test_review_show_and_gate(repo: tuple[Path, dict[str, str]], tmp_path: Path) -> None:
    """REVIEW=show opens the review once; REVIEW=gate stops on 'n' with develop unchanged (bundle v29).

    Args:
        repo: Prepared clone (fixture).
        tmp_path: Temporary directory (fixture).
    """
    work, env = repo
    calls = fake_review(tmp_path, env)
    commit(work, env, "feature/a", "develop", "a.txt")
    off = release(work, env, "--release-now=no", "--merge-only=no", stdin="")
    assert not calls.exists() and "Review" not in off.stdout
    sh(work, env, "git", "reset", "-q", "--hard", "origin/develop")
    commit(work, env, "feature/b", "develop", "b.txt")
    stopped = release(work, env, "minor", "-m", "New", "--review=gate", stdin="n\n", check=False)
    assert stopped.returncode == 1 and "not reviewed as OK - develop is unchanged" in stopped.stderr
    assert calls.read_text() == "develop feature/b\n"
    assert sh(work, env, "git", "rev-parse", "develop").stdout == \
        sh(work, env, "git", "rev-parse", "origin/develop").stdout
    sh(work, env, "git", "switch", "-q", "feature/b")
    done = release(work, env, "minor", "-m", "New", "--review=show", "--yes")
    assert calls.read_text().splitlines() == ["develop feature/b", "develop feature/b"]
    assert "review: done before in this run" in done.stdout and "v1.2.0" in remote_tags(work, env)


def test_review_gate_before_the_release(repo: tuple[Path, dict[str, str]], tmp_path: Path) -> None:
    """A release from develop with REVIEW=gate: 'n' restores version and changelog (bundle v29).

    Args:
        repo: Prepared clone (fixture).
        tmp_path: Temporary directory (fixture).
    """
    work, env = repo
    calls = fake_review(tmp_path, env)
    commit(work, env, "feature/a", "develop", "a.txt")
    release(work, env, stdin="n\nn\n")
    stopped = release(work, env, "minor", "-m", "New", "--review=gate", stdin="n\n", check=False)
    assert stopped.returncode == 1 and "not reviewed as OK - nothing was released" in stopped.stderr
    assert calls.read_text() == "main develop\n"
    assert sh(work, env, "git", "status", "--porcelain").stdout == ""
    done = release(work, env, "minor", "-m", "New", "--review=gate", "--yes", stdin="y\n")
    assert calls.read_text() == "main develop\nmain develop\n" and "Review main -> develop" in done.stdout
    assert "v1.2.0" in remote_tags(work, env)


def signing_key(home: Path, env: dict[str, str], work: Path) -> None:
    """Create an SSH key and configure git to sign with it and to check it (bundle v29).

    Args:
        home: Temporary home directory.
        env: Environment.
        work: Clone directory.
    """
    key = home / "signing"
    sh(work, env, "ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "test", "-f", str(key))
    signers = home / "allowed_signers"
    signers.write_text(f't@example.org namespaces="git" {(home / "signing.pub").read_text()}')
    for name, value in (("gpg.format", "ssh"), ("user.signingkey", str(key)),
                        ("gpg.ssh.allowedSignersFile", str(signers))):
        sh(work, env, "git", "config", "--global", name, value)


def test_release_tag_is_signed(repo: tuple[Path, dict[str, str]], home: Path) -> None:
    """SIGN=auto signs with user.signingkey and verifies; SIGN=no does not sign (bundle v29).

    Args:
        repo: Prepared clone (fixture).
        home: Temporary home directory (fixture).
    """
    work, env = repo
    commit(work, env, "feature/a", "develop", "a.txt")
    done = release(work, env, "minor", "-m", "Unsigned", "--yes")
    assert "v1.2.0 is not signed: git config user.signingkey is empty" in done.stdout
    signing_key(home, env, work)
    commit(work, env, "feature/b", "develop", "b.txt")
    done = release(work, env, "minor", "-m", "Signed", "--yes")
    assert "v1.3.0 is signed and verified" in done.stdout
    assert "BEGIN SSH SIGNATURE" in sh(work, env, "git", "cat-file", "tag", "v1.3.0").stdout
    sh(work, env, "git", "verify-tag", "v1.3.0")
    commit(work, env, "feature/c", "develop", "c.txt")
    done = release(work, env, "minor", "-m", "Not wanted", "--sign=no", "--yes")
    assert "BEGIN SSH SIGNATURE" not in sh(work, env, "git", "cat-file", "tag", "v1.4.0").stdout
    assert "is not signed" not in done.stdout


def test_sign_yes_needs_a_key(repo: tuple[Path, dict[str, str]]) -> None:
    """SIGN=yes without user.signingkey stops before anything is merged (bundle v29).

    Args:
        repo: Prepared clone (fixture).
    """
    work, env = repo
    commit(work, env, "feature/a", "develop", "a.txt")
    stopped = release(work, env, "minor", "-m", "New", "--sign=yes", "--yes", check=False)
    assert stopped.returncode == 1 and "SIGN=yes, but git config user.signingkey is empty" in stopped.stderr
    assert sh(work, env, "git", "rev-parse", "develop").stdout == \
        sh(work, env, "git", "rev-parse", "origin/develop").stdout
