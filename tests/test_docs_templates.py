"""Tests of the documentation gate (templates/docs_*.py, build_docs.sh; bundle v33, handover chapter 16).

Every test works on an invented repository in a temporary folder; pandoc, xelatex, mmdc and
rsvg-convert are fakes in PATH. The last test holds the bundle itself to the link check.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest
from docs_change import DocsChange
from docs_links import anchors, broken_links
from docs_state import DocsState

ROOT = Path(__file__).resolve().parents[1]
FILES = ("docs_state.py", "docs_names.py", "docs_links.py", "docs_change.py", "build_docs.sh")
USER = '---\ntitle: "Demo"\n---\n# Use\n`demo run`, alias `go`, --fast\n\n| `delay` | pause |\n'
DEVELOPER = "# Modules\n`alpha.py` holds `Alpha`\n"


def write(root: Path, path: str, text: str | bytes) -> None:
    """Write a file below a root, creating its folders.

    Args:
        root: Repository root.
        path: Path relative to the root.
        text: Content.
    """
    file = root / path
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_bytes(text if isinstance(text, bytes) else text.encode())


def parser() -> argparse.ArgumentParser:
    """Build the command line of the invented program.

    Returns:
        A parser with a hidden option and a command with an alias.
    """
    out = argparse.ArgumentParser()
    out.add_argument("--fast", help="quick")
    out.add_argument("--inner", help=argparse.SUPPRESS)
    out.add_subparsers().add_parser("run", aliases=["go"])
    return out


@pytest.fixture(name="state")
def fixture_state(tmp_path: Path) -> DocsState:
    """Build an invented project whose documentation is complete.

    Args:
        tmp_path: Temporary directory.

    Returns:
        The state of that project.
    """
    write(tmp_path, "src/demo/__init__.py", "")
    write(tmp_path, "src/demo/alpha.py", "class Alpha:\n    pass\n\n\nclass _Hidden:\n    pass\n")
    write(tmp_path, "examples/config.ini.sample", "# seconds = a comment\n[demo]\ndelay = 1\n")
    write(tmp_path, "docs/user.md", USER)
    write(tmp_path, "docs/developer.md", DEVELOPER)
    project = SimpleNamespace(
        PACKAGE="demo", COMMAND="demo", DOCUMENTS={"user": ("docs/user.md",), "developer": ("docs/developer.md",)},
        LIVING=("user", "developer"), PDF=(), PANDOC={}, IMAGES="docs/images", CLASSES="public",
        REFERENCE={"modules": "docs/developer.md", "classes": "docs/developer.md", "commands": "docs/user.md",
                   "options": "docs/user.md", "keys": "docs/user.md"},
        CONFIG_SAMPLE="examples/config.ini.sample", command_line=parser, generated=lambda: {})
    return DocsState(project, tmp_path)


def test_complete_documentation_passes(state: DocsState) -> None:
    """Nothing is reported for the complete project.

    Args:
        state: The invented project.
    """
    assert not [line for check in state.CHECKS for line in state.problems(check)]


def test_missing_names(state: DocsState) -> None:
    """Names count as whole words; private classes only with CLASSES = "all".

    Args:
        state: The invented project.
    """
    write(state.root, "docs/user.md", "not --faster, demo running\n")
    write(state.root, "docs/developer.md", "BetaAlpha.py, beta-alpha.py, BigAlpha\n")
    assert [line.split(": ", 1)[1].split(" is ")[0] for line in state.names()] == [
        "module src/demo/alpha.py", "class Alpha", "command `demo go`", "command `demo run`", "option --fast"]
    state.project.CLASSES = "all"
    assert any("_Hidden" in line for line in state.names())
    state.project.REFERENCE = {}
    assert not state.names() and not state.keys()


def test_reference_that_cannot_be_checked_fails(state: DocsState) -> None:
    """A missing document, sample or command line is a finding, never a silent pass.

    Args:
        state: The invented project.
    """
    (state.root / "docs/developer.md").unlink()
    (state.root / "examples/config.ini.sample").unlink()
    state.project.command_line = lambda: None
    assert "docs/developer.md: missing" in state.names()[0]
    assert "command_line() returns None" in state.names()[-1]
    assert "no key found" in state.keys()[0]


def test_options_of_a_help_text(state: DocsState) -> None:
    """A shell tool gives the text of its --help.

    Args:
        state: The invented project.
    """
    state.project.command_line = lambda: "usage: demo [--fast] [--dry-run]\n  --help  this text\n"
    assert state.names() == ["docs/user.md: option --dry-run is not described"]


@pytest.mark.parametrize(("text", "found"), [
    ("the delay of a start, `--no-delay`, `a delay b`", False), ("`delay`", True), ("`[demo] delay`", True),
    ("`demo.delay = 2`", True), ("~~~ini\n[demo]\ndelay = 1\n~~~\n", True), ("`x` delay `y`", False)])
def test_keys_count_only_as_code(state: DocsState, text: str, found: bool) -> None:
    """A key that is also a plain word must stand as code (session-snap: relaunch).

    Args:
        state: The invented project.
        text: Content of the user guide.
        found: Whether the key counts as described.
    """
    write(state.root, "docs/user.md", text)
    assert (not state.keys()) is found


def test_images_follow_their_sources(state: DocsState) -> None:
    """A changed source, a missing PNG and a vanished source are reported; a plain SVG is not.

    Args:
        state: The invented project.
    """
    write(state.root, "docs/images/flow.mmd", "graph TD\n")
    write(state.root, "docs/images/logo.svg", "<svg/>\n")
    assert state.stale_images() == ["docs/images/flow.mmd"]
    write(state.root, "docs/images/flow.png", b"png")
    state.record_images()
    assert not state.images()
    write(state.root, "docs/images/flow.mmd", "graph LR\n")
    assert state.images()[0].startswith("docs/images/flow.mmd: ")
    (state.root / "docs/images/flow.mmd").unlink()
    assert "is listed but does not exist" in state.images()[0]


def test_pdf_carries_the_stamp_of_its_sources(state: DocsState) -> None:
    """A PDF counts only with the hash of its Markdown, its images and its options.

    Args:
        state: The invented project.
    """
    state.project.PDF = ("user",)
    write(state.root, "docs/user.md", USER + "![a](images/a.png)\n")
    assert "docs/user.pdf: not built" in state.pdf()[0]
    write(state.root, "docs/user.pdf", f"<< /Subject ({state.stamp('user')}) >>".encode())
    assert not state.pdf()
    write(state.root, "docs/images/a.png", b"new")
    assert state.stale_pdfs() == ["user"]
    before = state.stamp("user")
    state.project.PANDOC = {"user": ("--toc",)}
    assert state.stamp("user") != before and "--toc" in state.pandoc("user")


def test_subject_reader() -> None:
    """The reader understands a plain string and a UTF-16 hex string."""
    assert DocsState.pdf_subject(b"<< /Subject (source-sha256: ab) >>") == "source-sha256: ab"
    hexed = ("feff" + "source".encode("utf-16-be").hex()).encode()
    assert DocsState.pdf_subject(b"<</Subject<" + hexed + b">>>") == "source"
    assert DocsState.pdf_subject(b"%PDF-1.5 stream\nnot compressed endstream") is None


def test_titles_without_release_and_date(state: DocsState) -> None:
    """Only living documents may not name a release or a date.

    Args:
        state: The invented project.
    """
    write(state.root, "docs/user.md", '---\ntitle: "demo 1.2.3"\ndate: 2026-11-09\n---\n')
    assert len(state.titles()) == 2
    state.project.LIVING = ()
    assert not state.titles()


def test_links_and_anchors(state: DocsState) -> None:
    """Missing files and anchors are reported; code and addresses are ignored.

    Args:
        state: The invented project.
    """
    write(state.root, "README.md", "[a](docs/user.md#use) [b](docs/user.md#none) [c](no.md) [d](https://x.example/#q)\n"
          "`[e](no.md)`\n~~~text\n[f](no.md)\n~~~\n[g]: docs/gone.md\n"
          "<img src=\"docs/images/no.png\">\n[h](/docs/user.md)\n")
    assert [line.split(": ")[0] + line.split(": link ")[1].split(":")[0] for line in broken_links(state.root)] == [
        "README.md:1docs/user.md#none", "README.md:1no.md", "README.md:6docs/gone.md", "README.md:7docs/images/no.png"]


def test_anchor_rules() -> None:
    """GitHub's and pandoc's identifiers, explicit ids and repeated headings are known."""
    found = anchors('# 1. The `check.sh` (new)\n# Twice\n# Twice\n# Own {#mine}\n<a id="here"></a>\n~~~\n# no\n~~~\n')
    assert {"1-the-checksh-new", "the-check.sh-new", "twice", "twice-1", "mine", "here"} <= found
    assert "no" not in found


# --- docs_change.py ---------------------------------------------------------------


def git(root: Path, *args: str) -> None:
    """Run git with an invented identity and without the user's configuration.

    Args:
        root: Repository root.
        *args: Arguments of git.
    """
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull)
    for who in ("AUTHOR", "COMMITTER"):
        env.update({f"GIT_{who}_NAME": "t", f"GIT_{who}_EMAIL": "t@example.org"})
    subprocess.run(["git", "-C", str(root), *args], env=env, check=True, capture_output=True, timeout=300)


def commit(root: Path, message: str) -> None:
    """Commit everything.

    Args:
        root: Repository root.
        message: Commit message.
    """
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", message)


def changelog(*lines: str) -> str:
    """Build a changelog whose newest entries are given.

    Args:
        *lines: Lines of the section [Unreleased].

    Returns:
        The content of CHANGELOG.md.
    """
    return "\n".join(["# Changelog", "", "## [Unreleased]", *lines, "", "## [1.0.0] - 2026-01-01", "### Added",
                      "- first", ""])


@pytest.fixture(name="repo")
def fixture_repo(tmp_path: Path) -> Path:
    """Build a repository with the release v1.0.0 and the check on develop.

    Args:
        tmp_path: Temporary directory.

    Returns:
        Its root, with the branch feature/x checked out.
    """
    git(tmp_path, "init", "-q", "-b", "develop")
    write(tmp_path, "CHANGELOG.md", changelog())
    write(tmp_path, "tools/docs_change.py", "present\n")
    commit(tmp_path, "release")
    git(tmp_path, "tag", "-a", "v1.0.0", "-m", "release")
    git(tmp_path, "switch", "-q", "-c", "feature/x")
    return tmp_path


def test_announced_change_needs_documentation_and_decision(repo: Path) -> None:
    """The same answer before and after the commit; a fix needs neither.

    Args:
        repo: The repository.
    """
    write(repo, "CHANGELOG.md", changelog("### Fixed", "- a fix"))
    assert not DocsChange(repo).problems()
    write(repo, "CHANGELOG.md", changelog("### Added", "- a key"))
    found = DocsChange(repo).problems()
    assert len(found) == 2 and "no file below docs/" in found[0] and "no word on the decision" in found[1]
    commit(repo, "key")
    assert DocsChange(repo).problems() == found
    write(repo, "docs/user.md", "key\n")
    write(repo, "docs/decisions/0001-key.md", "# key\n")
    assert not DocsChange(repo).problems()
    commit(repo, "documentation in a second commit of the branch")
    assert not DocsChange(repo).problems()


@pytest.mark.parametrize(("lines", "part"), [
    (("<!-- docs: none - internal -->", "<!-- decision: none - small -->"), ""),
    (("<!-- docs: none -->", "<!-- decision: none - small -->"), "'docs: none' is not valid"),
    (("<!-- docs: none - internal -->", "<!-- decision: no -->"), "'decision: no' is not valid"),
    (("<!-- docs: none - internal -->", "<!-- decision: 0007 -->"), "docs/decisions/0007-*.md does not exist")])
def test_declarations(repo: Path, lines: tuple[str, ...], part: str) -> None:
    """An exception needs its reason, a named record must exist.

    Args:
        repo: The repository.
        lines: Declarations below the entry.
        part: Expected part of the only finding; empty for none.
    """
    write(repo, "CHANGELOG.md", changelog("### Changed", "- x", *lines))
    found = DocsChange(repo).problems()
    assert len(found) == bool(part) and part in "".join(found)


def test_each_merge_answers_for_itself(repo: Path) -> None:
    """A documented change does not cover the next one, and a release commit is no change.

    Args:
        repo: The repository.
    """
    first = ("### Added", "- one", "<!-- docs: none - internal -->", "<!-- decision: none - small -->")
    write(repo, "CHANGELOG.md", changelog(*first))
    commit(repo, "one")
    git(repo, "switch", "-q", "develop")
    git(repo, "merge", "-q", "--no-ff", "-m", "Merge one", "feature/x")
    assert not DocsChange(repo).problems()
    git(repo, "switch", "-q", "-c", "feature/y")
    write(repo, "CHANGELOG.md", changelog(*first, "- two"))
    commit(repo, "two")
    git(repo, "switch", "-q", "develop")
    git(repo, "merge", "-q", "--no-ff", "-m", "Merge two", "feature/y")
    found = DocsChange(repo).problems()
    assert len(found) == 2 and all("Merge two" in line for line in found)
    git(repo, "switch", "-q", "-c", "feature/z")
    write(repo, "CHANGELOG.md", changelog(*first, "- two", *first[2:]))
    assert not DocsChange(repo).problems()              # the answer may follow later ...
    commit(repo, "answer")
    git(repo, "switch", "-q", "develop")
    git(repo, "merge", "-q", "--no-ff", "-m", "Merge answer", "feature/z")
    assert not DocsChange(repo).problems()
    write(repo, "CHANGELOG.md", changelog(*first, "- two", *first[2:], "- three"))
    found = DocsChange(repo).problems()                 # ... but covers only the change before it
    assert len(found) == 2 and all("this branch" in line for line in found)
    text = (repo / "CHANGELOG.md").read_text().replace("## [Unreleased]", "## [Unreleased]\n\n## [1.1.0] - 2026-01-02")
    write(repo, "CHANGELOG.md", text)
    commit(repo, "demo 1.1.0")
    git(repo, "tag", "-a", "v1.1.0", "-m", "release")
    assert not DocsChange(repo).problems()


def test_changes_before_the_adoption_are_not_checked(repo: Path) -> None:
    """Only a given start looks at changes made without the check in the tree.

    Args:
        repo: The repository.
    """
    git(repo, "rm", "-q", "tools/docs_change.py")
    write(repo, "CHANGELOG.md", changelog("### Added", "- old"))
    commit(repo, "old")
    assert not DocsChange(repo).problems() and len(DocsChange(repo, "v1.0.0").problems()) == 2


def test_shallow_clone_is_refused(repo: Path, tmp_path_factory: pytest.TempPathFactory) -> None:
    """Without the history the check stops instead of passing.

    Args:
        repo: The repository.
        tmp_path_factory: Gives the folder of the clone.
    """
    commit_file = repo / "docs" / "a.md"
    write(repo, "docs/a.md", "a\n")
    assert commit_file.is_file()
    commit(repo, "second")
    clone = tmp_path_factory.mktemp("shallow") / "clone"
    git(repo, "clone", "-q", "--depth", "1", f"file://{repo}", str(clone))
    with pytest.raises(RuntimeError, match="shallow clone"):
        DocsChange(clone).problems()


# --- command line and build script --------------------------------------------------

PROJECT_END = '''

def command_line():
    """Text."""
    return "--fast"


def generated():
    """Text."""
    return {"docs/api.md": "# API\\n"}
'''
FAKES = {
    "pandoc": 'echo "pandoc" >>"$CALLS"\nwhile (($#)); do case "$1" in -o) out=$2; shift ;; subject=*) s=${1#*=} ;;'
              ' esac; shift; done\nprintf "<< /Subject (%s) >>" "$s" >"$out"\n',
    "xelatex": "exit 0\n",
    "mmdc": 'echo "mmdc" >>"$CALLS"\nwhile (($#)); do [[ $1 != -o ]] || echo png >"$2"; shift; done\n',
}


@pytest.fixture(name="project")
def fixture_project(state: DocsState, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Copy the templates into the invented project and put the fakes into PATH.

    Args:
        state: The invented project.
        monkeypatch: Sets the environment.

    Returns:
        The root of the project.
    """
    root = state.root
    for name in FILES:
        write(root, f"tools/{name}", (ROOT / "templates" / name).read_bytes())
    shutil.copy2(ROOT / "tools" / "output.sh", root / "tools" / "output.sh")
    text = (ROOT / "templates" / "docs_project.py").read_text(encoding="utf-8").split("\n\ndef command_line")[0]
    text = text.replace('"demo_tool"', '"demo"').replace('"demo-tool"', '"demo"')
    write(root, "tools/docs_project.py", text.replace("] = ()", '] = ("user",)') + PROJECT_END)
    write(root, "docs/images/flow.mmd", "graph TD\n")
    for name, body in FAKES.items():
        write(root, f"bin/{name}", "#!/usr/bin/env bash\n" + body)
        (root / "bin" / name).chmod(0o755)
    monkeypatch.setenv("PATH", f"{root / 'bin'}:{os.environ['PATH']}")
    monkeypatch.setenv("CALLS", str(root / "calls"))
    monkeypatch.setenv("NO_COLOR", "1")
    return root


def build(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Run build_docs.sh of the project.

    Args:
        root: Root of the project.
        *args: Its arguments.

    Returns:
        The finished process.
    """
    return subprocess.run(["bash", str(root / "tools" / "build_docs.sh"), *args], text=True,
                          capture_output=True, check=False, timeout=300)


def test_build_brings_everything_up_to_date_once(project: Path) -> None:
    """The first run builds, the second changes nothing, --all builds again.

    Args:
        project: Root of the project.
    """
    before = build(project, "--check")
    assert before.returncode == 1 and before.stdout.count("run tools/build_docs.sh") == 3
    done = build(project)
    assert done.returncode == 0 and "DONE" in done.stdout, done.stdout + done.stderr
    assert (project / "docs/api.md").read_text() == "# API\n"
    assert (project / "calls").read_text().split() == ["mmdc", "pandoc"]
    assert build(project).stdout.count("SKIP") == 3
    assert (project / "calls").read_text().split() == ["mmdc", "pandoc"]
    assert build(project, "--all").returncode == 0
    assert (project / "calls").read_text().split() == ["mmdc", "pandoc"] * 2


def test_build_stops_with_a_reason(project: Path) -> None:
    """A finding gives exit 1, a broken project file and a wrong argument exit 2.

    Args:
        project: Root of the project.
    """
    write(project, "docs/user.md", "nothing\n")
    done = build(project)
    assert done.returncode == 1 and "option --fast is not described" in done.stdout and "FAILED" in done.stdout
    write(project, "tools/docs_project.py", "raise ImportError('no tk')\n")
    assert build(project).returncode == 2
    assert build(project, "--wrong").returncode == 2


def test_manifest_is_current() -> None:
    """manifests/docs.sha256 lists every file that projects copy byte for byte."""
    lines = (ROOT / "manifests" / "docs.sha256").read_text(encoding="utf-8").splitlines()
    listed = {line.split(maxsplit=1)[1]: line.split(maxsplit=1)[0] for line in lines}
    names = {f"tools/{name}": name for name in FILES} | {"tests/test_docs_current.py": "test_docs_current.py"}
    assert listed == {path: hashlib.sha256((ROOT / "templates" / name).read_bytes()).hexdigest()
                      for path, name in names.items()}, "run manifests/make.sh"


def test_links_of_the_bundle() -> None:
    """The bundle keeps its own link rule."""
    assert not broken_links(ROOT)
