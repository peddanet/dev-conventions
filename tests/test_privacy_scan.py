"""Tests of scripts/privacy_scan.py, the privacy gate of this repository.

Each test builds a small git repository in a temporary folder, copies the
scan into it and points XDG_CONFIG_HOME at a temporary configuration, so the
real lists of the machine are never read.
"""
from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
from pathlib import Path

import pytest

SCAN = Path(__file__).resolve().parent.parent / "scripts" / "privacy_scan.py"
NOREPLY = "1+demo@users.noreply.github.com"


def git(repo: Path, *args: str, email: str = NOREPLY) -> None:
    """Run git in the test repository with a fixed identity."""
    env = {**os.environ, "GIT_AUTHOR_NAME": "demo", "GIT_AUTHOR_EMAIL": email,
           "GIT_COMMITTER_NAME": "demo", "GIT_COMMITTER_EMAIL": email}
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True,
                   env=env, timeout=300)


@pytest.fixture(name="repo")
def fixture_repo(tmp_path: Path) -> Path:
    """A repository with the scan and one clean file."""
    repo = tmp_path / "repo"
    (repo / "scripts").mkdir(parents=True)
    shutil.copy(SCAN, repo / "scripts" / "privacy_scan.py")
    (repo / "README.md").write_text("Lorem ipsum dolor sit amet.\n", encoding="utf-8")
    git(repo, "init", "-q", "-b", "main")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "base")
    return repo


def lists(tmp_path: Path, tool: str = "dev-conventions", deny: str = "", allow: str = "") -> Path:
    """Write deny and allow list of one tool; return the configuration folder."""
    config = tmp_path / "config"
    folder = config / tool / "privacy"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "denylist.txt").write_text(deny, encoding="utf-8")
    (folder / "allowlist.txt").write_text(allow, encoding="utf-8")
    return config


def scan(repo: Path, config: Path, ci: bool = False) -> subprocess.CompletedProcess[str]:
    """Run the scan of the test repository."""
    env = {k: v for k, v in os.environ.items() if k != "CI"}
    env["XDG_CONFIG_HOME"] = str(config)
    if ci:
        env["CI"] = "true"
    return subprocess.run(["python3", str(repo / "scripts" / "privacy_scan.py")],
                          capture_output=True, text=True, env=env, check=False, timeout=300)


def commit_file(repo: Path, name: str, text: str, message: str = "add", email: str = NOREPLY) -> None:
    """Add and commit one file."""
    (repo / name).write_text(text, encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", message, email=email)


def test_no_terms_fails(repo: Path, tmp_path: Path) -> None:
    """Without local terms the gate fails instead of passing silently."""
    done = scan(repo, lists(tmp_path))
    assert done.returncode == 2
    assert "no local terms" in done.stderr


def test_no_terms_skipped_in_ci(repo: Path, tmp_path: Path) -> None:
    """CI has no local list by design: the scan says so and passes."""
    done = scan(repo, lists(tmp_path), ci=True)
    assert done.returncode == 0
    assert "skipped in CI" in done.stdout


def test_term_in_file_is_found(repo: Path, tmp_path: Path) -> None:
    """A listed term in a tracked file is a finding with file and line."""
    commit_file(repo, "notes.md", "one\nthe ipsumhost server\n")
    done = scan(repo, lists(tmp_path, deny="ipsumhost\n"))
    assert done.returncode == 1
    assert "notes.md:2: ipsumhost" in done.stdout


def test_allowed_phrase_is_not_found(repo: Path, tmp_path: Path) -> None:
    """A term inside an allowed phrase is permitted there."""
    commit_file(repo, "notes.md", "the harbourlight shines\n")
    done = scan(repo, lists(tmp_path, deny="harbourlight\n", allow="the harbourlight shines\n"))
    assert done.returncode == 0, done.stdout


def test_lists_of_other_tools_are_read(repo: Path, tmp_path: Path) -> None:
    """The deny list of another tool (here: mediatools) protects the bundle too."""
    commit_file(repo, "notes.md", "loremproject\n")
    config = lists(tmp_path, deny="unrelatedterm\n")
    lists(tmp_path, tool="mediatools", deny="loremproject\n")
    done = scan(repo, config)
    assert done.returncode == 1
    assert "notes.md:1: loremproject" in done.stdout
    assert "mediatools/privacy/denylist.txt" in done.stdout


def test_term_in_commit_message_is_found(repo: Path, tmp_path: Path) -> None:
    """Commit messages are scanned as well."""
    commit_file(repo, "notes.md", "clean\n", message="fix for ipsumhost")
    done = scan(repo, lists(tmp_path, deny="ipsumhost\n"))
    assert done.returncode == 1
    assert "commit messages" in done.stdout


def test_private_address_is_found(repo: Path, tmp_path: Path) -> None:
    """A commit with an address that is no no-reply address is refused."""
    commit_file(repo, "notes.md", "clean\n", email="someone@example.invalid")
    done = scan(repo, lists(tmp_path, deny="unrelatedterm\n"))
    assert done.returncode == 1
    assert "not a no-reply address" in done.stdout


def test_image_is_checked_through_its_tape(repo: Path, tmp_path: Path) -> None:
    """A recording with a tracked VHS tape is checked through the tape, without OCR."""
    (repo / "docs").mkdir()
    (repo / "docs" / "check.gif").write_bytes(b"GIF89a\0\0")
    commit_file(repo, "docs/check.tape", 'Output docs/check.gif\nType "cd ipsumhost"\n')
    done = scan(repo, lists(tmp_path, deny="ipsumhost\n"))
    assert done.returncode == 1
    assert "docs/check.tape:2: ipsumhost" in done.stdout
    assert "checked through their text source" in done.stdout


def sources(config: Path, text: str) -> None:
    """Write sources.txt of the bundle into a configuration folder."""
    folder = config / "dev-conventions" / "privacy"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "sources.txt").write_text(text, encoding="utf-8")


def test_folder_names_of_a_source_are_terms(repo: Path, tmp_path: Path) -> None:
    """'folders PATH except ...': the folder names below PATH are terms, the excepted ones are not."""
    root = tmp_path / "lorem collection"
    for name in ("dolorhost", "_skipped", "ametfolder"):
        (root / name).mkdir(parents=True)
    (root / "notafolder.txt").write_text("x", encoding="utf-8")
    commit_file(repo, "notes.md", "the dolorhost and _skipped and notafolder.txt\n")
    config = lists(tmp_path, deny="unrelatedterm\n")
    sources(config, f'# private places\nfolders "{root}" except _skipped\n')
    done = scan(repo, config)
    assert done.returncode == 1, done.stdout + done.stderr
    assert "notes.md:1: dolorhost" in done.stdout
    assert "notes.md:1: _skipped" not in done.stdout
    assert "notes.md:1: notafolder" not in done.stdout
    assert "source line 2: folders, 2 term(s)" in done.stdout
    assert str(root) not in done.stdout


def test_list_source_is_read(repo: Path, tmp_path: Path) -> None:
    """'list PATH': one more term file outside <config>/<tool>/privacy/."""
    extra = tmp_path / "state" / "privacy_denylist.txt"
    extra.parent.mkdir(parents=True)
    extra.write_text("# terms of a tool not migrated yet\nsitamethost\n", encoding="utf-8")
    commit_file(repo, "notes.md", "sitamethost\n")
    config = lists(tmp_path, deny="unrelatedterm\n")
    sources(config, f"list {extra}\n")
    done = scan(repo, config)
    assert done.returncode == 1
    assert "notes.md:1: sitamethost" in done.stdout


@pytest.mark.parametrize("line, message", [
    ("folders {missing}", "does not exist"),
    ("list {missing}", "does not exist"),
    ("mirror ~/lorem", "unknown kind"),
    ("folders relative/path", "must be absolute"),
    ("folders", "needs a path"),
    ("list ~/lorem except a", "unexpected"),
])
def test_unusable_source_fails_the_scan(repo: Path, tmp_path: Path, line: str, message: str) -> None:
    """A source that cannot be read fails the scan (exit 2) instead of being skipped silently."""
    config = lists(tmp_path, deny="unrelatedterm\n")
    sources(config, line.format(missing=tmp_path / "not-mounted") + "\n")
    done = scan(repo, config)
    assert done.returncode == 2
    assert message in done.stderr


def test_sources_sample_parses() -> None:
    """examples/privacy/sources.sample.txt is accepted by the parser and uses both kinds."""
    sample = Path(__file__).resolve().parent.parent / "examples" / "privacy" / "sources.sample.txt"
    spec = importlib.util.spec_from_file_location("privacy_scan", SCAN)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    entries = module.parse_sources(sample.read_text(encoding="utf-8"))
    assert {kind for _, kind, _, _ in entries} == {"folders", "list"}
    assert all(os.path.isabs(path) for _, _, path, _ in entries)
