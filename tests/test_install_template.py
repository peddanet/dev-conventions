"""Tests of templates/install.sh (stand-alone installer, bundle v28).

Every test works in its own HOME below tmp_path, without network: the repositories are local
bare repositories (file://), pip is replaced by a fake (PIP_INSTALL_CMD) that writes the program
into the venv, and git reads no system or user configuration of the machine.
"""
from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "templates" / "install.sh"
END_MARKER = "# --- end of project block (do not edit below) ---\n"
FAKE_PIP = """#!/usr/bin/env bash
# fake pip: "installs" the release of the source folder $2 into the venv $1
set -euo pipefail
if [[ -n "${FAKE_PIP_FAIL_INDEX:-}" && -n "${PIP_INDEX_URL:-}" ]]; then
    echo "fake pip: index $PIP_INDEX_URL not reachable" >&2
    exit 1
fi
printf '%s\\n' "${PIP_INDEX_URL:-PyPI}" >> "$1/pip-calls"
mkdir -p "$1/bin"
printf '#!/bin/sh\\necho "example-tool %s"\\n' "$(cat "$2/VERSION")" > "$1/bin/example-tool"
chmod 755 "$1/bin/example-tool"
"""


def run(args: list[str], env: dict[str, str], cwd: Path | None = None,
        check: bool = False) -> subprocess.CompletedProcess[str]:
    """Run a command with a time limit.

    Args:
        args: Command line.
        env: Environment.
        cwd: Working directory.
        check: Raise on a non-zero exit code.

    Returns:
        The finished process with its output.
    """
    return subprocess.run(args, cwd=cwd, env=env, text=True, capture_output=True, check=check,
                          timeout=300)


def installer(path: Path, **block: str) -> Path:
    """Write a copy of the template with the given project block values.

    Args:
        path: Target file.
        **block: Values of the project block (e.g. DEFAULT_REPO_URL="...").

    Returns:
        The written file.
    """
    text = TEMPLATE.read_text(encoding="utf-8")
    head, body = text.split(END_MARKER, 1)
    for key, value in block.items():
        head, count = re.subn(rf'^{key}="[^"\n]*"', f'{key}="{value}"', head, flags=re.MULTILINE)
        assert count == 1, key
    path.write_text(head + END_MARKER + body, encoding="utf-8")
    path.chmod(0o755)
    return path


class World:
    """A HOME, a bare repository with releases and the environment for install.sh."""

    def __init__(self, tmp: Path) -> None:
        """Create HOME, the fake pip and an empty bare repository.

        Args:
            tmp: Temporary directory.
        """
        self.tmp = tmp
        self.home = tmp / "home"
        self.home.mkdir()
        fake = tmp / "fakepip"
        fake.write_text(FAKE_PIP, encoding="utf-8")
        fake.chmod(0o755)
        self.env = {"HOME": str(self.home), "PATH": os.environ["PATH"], "NO_COLOR": "1",
                    "GIT_CONFIG_NOSYSTEM": "1", "PIP_INSTALL_CMD": str(fake), "LC_ALL": "C.UTF-8"}
        self.git("config", "--global", "user.name", "Test")
        self.git("config", "--global", "user.email", "test@example.org")
        self.git("config", "--global", "init.defaultBranch", "main")
        self.bare = tmp / "origin.git"
        self.git("init", "--quiet", "--bare", str(self.bare))
        self.work = tmp / "work"
        self.git("clone", "--quiet", str(self.bare), str(self.work))
        (self.work / "pyproject.toml").write_text('[project]\nname = "example-tool"\n', encoding="utf-8")
        self.url = f"file://{self.bare}"

    def git(self, *args: str, cwd: Path | None = None) -> str:
        """Run git in the test HOME.

        Args:
            *args: git arguments.
            cwd: Working directory.

        Returns:
            Standard output.
        """
        return run(["git", *args], self.env, cwd=cwd, check=True).stdout

    def release(self, version: str, key: Path | None = None) -> None:
        """Commit VERSION, tag it (signed with key if given) and push.

        Args:
            version: Version without "v".
            key: Private SSH key for a signed tag.
        """
        (self.work / "VERSION").write_text(version, encoding="utf-8")
        self.git("add", "-A", cwd=self.work)
        self.git("commit", "--quiet", "-m", f"release {version}", cwd=self.work)
        if key is None:
            self.git("tag", "-a", "-m", version, f"v{version}", cwd=self.work)
        else:
            self.git("-c", "gpg.format=ssh", "-c", f"user.signingkey={key}", "tag", "-s", "-m", version,
                     f"v{version}", cwd=self.work)
        self.git("push", "--quiet", "origin", "HEAD:main", f"v{version}", cwd=self.work)

    def conf(self, text: str) -> None:
        """Write ~/.config/example-tool/install.conf.

        Args:
            text: File content.
        """
        path = self.home / ".config" / "example-tool" / "install.conf"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def install(self, script: Path, *args: str) -> subprocess.CompletedProcess[str]:
        """Run an installer.

        Args:
            script: The installer file.
            *args: Its arguments.

        Returns:
            The finished process.
        """
        return run(["bash", str(script), *args], self.env, cwd=self.tmp)

    @property
    def data(self) -> Path:
        """Return the data folder of the tool."""
        return self.home / ".local" / "share" / "example-tool"

    @property
    def link(self) -> Path:
        """Return the command link."""
        return self.home / ".local" / "bin" / "example-tool"

    def state(self) -> dict[str, str]:
        """Return install.state as a dictionary."""
        text = (self.data / "install.state").read_text(encoding="utf-8")
        return dict(line.split("=", 1) for line in text.splitlines())


@pytest.fixture(name="world")
def fixture_world(tmp_path: Path) -> World:
    """Provide a World with the releases 1.0.0 and 1.1.0.

    Args:
        tmp_path: Temporary directory (fixture).

    Returns:
        The prepared World.
    """
    world = World(tmp_path)
    world.release("1.0.0")
    world.release("1.1.0")
    return world


def test_installs_newest_release_from_install_conf(world: World) -> None:
    """install.conf names the repository: the newest tag is installed, linked, copied and noted."""
    world.conf(f"# own server\nREPO_URL={world.url}\n")
    result = world.install(installer(world.tmp / "install.sh"))
    assert result.returncode == 0, result.stderr + result.stdout
    assert "install.conf: " + world.url in result.stdout
    assert run([str(world.link), "--version"], world.env).stdout.strip() == "example-tool 1.1.0"
    assert world.link.resolve() == (world.data / "venv" / "bin" / "example-tool").resolve()
    assert (world.data / "install.sh").read_bytes() == (world.tmp / "install.sh").read_bytes()
    state = world.state()
    assert state["tag"] == "v1.1.0" and state["url"] == world.url and state["source"] == "install.conf"
    assert state["commit"] == world.git("rev-parse", "v1.1.0^{commit}", cwd=world.work).strip()
    assert state["signature"] == "not checked"
    assert "DONE" in result.stdout


def test_given_tag_is_installed_also_as_downgrade(world: World) -> None:
    """A tag on the command line is installed even when it is older."""
    script = installer(world.tmp / "install.sh", DEFAULT_REPO_URL=world.url)
    assert world.install(script).returncode == 0
    result = world.install(script, "v1.0.0")
    assert result.returncode == 0, result.stderr
    assert world.state()["tag"] == "v1.0.0"
    assert "project default" in result.stdout


def test_unknown_tag_and_bad_argument(world: World) -> None:
    """An unknown tag fails with 1, a malformed one and an unknown option with 2."""
    script = installer(world.tmp / "install.sh", DEFAULT_REPO_URL=world.url)
    result = world.install(script, "v9.9.9")
    assert result.returncode == 1 and "unknown release v9.9.9" in result.stderr
    assert world.install(script, "--version", "1.0").returncode == 2
    assert world.install(script, "--frobnicate").returncode == 2
    assert not world.link.exists()


def test_no_source_names_the_config_file(world: World) -> None:
    """Without any source the run stops with 2 and says where to write the address."""
    result = world.install(installer(world.tmp / "install.sh"))
    assert result.returncode == 2
    assert "install.conf" in result.stderr and "REPO_URL" in result.stderr


def test_wrong_key_in_install_conf(world: World) -> None:
    """install.conf is read, never run: an unknown key stops with 2 and file:line."""
    world.conf(f"REPO_URL={world.url}\nREPO=x\n")
    result = world.install(installer(world.tmp / "install.sh"))
    assert result.returncode == 2
    assert "install.conf:2: unknown key REPO" in result.stderr


def test_next_source_when_the_first_does_not_answer(world: World) -> None:
    """The first REPO_URL is down: a note, then the second (e.g. the Forgejo mirror) is used."""
    world.conf(f"REPO_URL=file://{world.tmp}/missing.git\nREPO_URL={world.url}\n")
    result = world.install(installer(world.tmp / "install.sh"))
    assert result.returncode == 0, result.stderr
    assert "no answer from install.conf" in result.stdout
    assert world.state()["url"] == world.url


def test_list_and_latest_print_only_data(world: World) -> None:
    """--list and --latest print the tags only (for "<tool> update")."""
    script = installer(world.tmp / "install.sh", DEFAULT_REPO_URL=world.url)
    assert world.install(script, "--list").stdout == "v1.0.0\nv1.1.0\n"
    assert world.install(script, "--latest").stdout == "v1.1.0\n"


def test_update_from_the_installed_copy_uses_the_last_source(world: World) -> None:
    """The copy below the data folder finds the source in install.state and installs a new tag."""
    assert world.install(installer(world.tmp / "install.sh"), "--from", world.url).returncode == 0
    world.release("1.2.0")
    copy = world.data / "install.sh"
    assert world.install(copy, "--latest").stdout == "v1.2.0\n"
    result = world.install(copy)
    assert result.returncode == 0, result.stderr
    assert "last install" in result.stdout and world.state()["tag"] == "v1.2.0"


def test_clone_installs_pushed_tags_from_origin(world: World) -> None:
    """In a clone the installer takes the tags of "origin", never the working tree."""
    script = installer(world.work / "install.sh")
    (world.work / "VERSION").write_text("9.9.9-dirty", encoding="utf-8")
    result = world.install(script)
    assert result.returncode == 0, result.stderr
    assert "clone origin" in result.stdout
    assert run([str(world.link), "--version"], world.env).stdout.strip() == "example-tool 1.1.0"


def test_missing_system_package_prints_the_apt_command(world: World) -> None:
    """A missing command: the full sudo apt install line and exit code 3, nothing installed."""
    script = installer(world.tmp / "install.sh", DEFAULT_REPO_URL=world.url,
                       SYSTEM_PACKAGES="no-such-command-xyz=demo-package")
    result = world.install(script)
    assert result.returncode == 3
    assert "sudo apt install demo-package" in result.stdout
    assert not world.data.exists()


def test_foreign_file_at_the_link_is_kept(world: World) -> None:
    """A file the installer did not make stays; the run stops with 1."""
    world.link.parent.mkdir(parents=True)
    world.link.write_text("mine\n", encoding="utf-8")
    result = world.install(installer(world.tmp / "install.sh", DEFAULT_REPO_URL=world.url))
    assert result.returncode == 1 and "refusing to replace" in result.stderr
    assert world.link.read_text(encoding="utf-8") == "mine\n"


def test_package_index_and_public_fallback(world: World) -> None:
    """PACKAGE_INDEX is tried first; PyPI only when ALLOW_PUBLIC_INDEX=yes, with a note."""
    world.conf(f"REPO_URL={world.url}\nPACKAGE_INDEX=http://index.invalid/simple\n")
    script = installer(world.tmp / "install.sh")
    env = dict(world.env, FAKE_PIP_FAIL_INDEX="1")
    result = run(["bash", str(script)], env)
    assert result.returncode == 1 and "ALLOW_PUBLIC_INDEX=no" in result.stderr
    world.conf(f"REPO_URL={world.url}\nPACKAGE_INDEX=http://index.invalid/simple\nALLOW_PUBLIC_INDEX=yes\n")
    result = run(["bash", str(script)], env)
    assert result.returncode == 0, result.stderr
    assert "falling back to PyPI" in result.stdout
    world.conf(f"REPO_URL={world.url}\nPACKAGE_INDEX=http://index.invalid/simple\n")
    assert world.install(script).returncode == 0
    assert (world.data / "venv" / "pip-calls").read_text(encoding="utf-8").splitlines()[-1] \
        == "http://index.invalid/simple"


@pytest.mark.skipif(shutil.which("ssh-keygen") is None, reason="ssh-keygen missing (openssh-client)")
def test_signed_tags(tmp_path: Path) -> None:
    """With ALLOWED_SIGNERS: a signed tag installs, an unsigned or foreign one stops with 4.

    Args:
        tmp_path: Temporary directory (fixture).
    """
    world = World(tmp_path)
    keys = {}
    for name in ("owner", "stranger"):
        key = tmp_path / name
        run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", name, "-f", str(key)], world.env, check=True)
        keys[name] = key
    signers = "owner@example.org " + (tmp_path / "owner.pub").read_text(encoding="utf-8").strip()
    script = installer(tmp_path / "install.sh", DEFAULT_REPO_URL=world.url, ALLOWED_SIGNERS=signers)
    world.release("1.0.0", key=keys["owner"])
    result = world.install(script)
    assert result.returncode == 0, result.stderr + result.stdout
    assert world.state()["signature"] == "verified"
    world.release("1.1.0")
    result = world.install(script)
    assert result.returncode == 4 and "no valid signature" in result.stderr
    world.release("1.2.0", key=keys["stranger"])
    assert world.install(script).returncode == 4
    assert world.state()["tag"] == "v1.0.0"


def installer_body() -> bytes:
    """Return the part of the template after the project block."""
    return TEMPLATE.read_bytes().split(END_MARKER.encode(), 1)[1]


def test_project_block_markers_and_body_hash() -> None:
    """One project block; manifests/install-body.sha256 names the hash of the part after it."""
    text = TEMPLATE.read_text(encoding="utf-8")
    assert text.count("# --- project block (edit) ---\n") == 1 and text.count(END_MARKER) == 1
    line = (ROOT / "manifests" / "install-body.sha256").read_text(encoding="utf-8").split()
    assert line[0] == hashlib.sha256(installer_body()).hexdigest(), "run manifests/make.sh"


def test_output_functions_equal_tools_output_sh() -> None:
    """The embedded output functions are the same lines as in tools/output.sh (one look)."""
    template = TEMPLATE.read_text(encoding="utf-8")
    library = (ROOT / "tools" / "output.sh").read_text(encoding="utf-8")
    for name in ("visible", "pad", "title", "stage", "info", "detail", "pass", "fail", "skip", "note"):
        pattern = re.compile(rf"^{name}\(\) \{{.*?(?:\}}$)", re.MULTILINE | re.DOTALL)
        found = pattern.search(library)
        assert found is not None, name
        assert found.group(0) in template, f"{name}() differs from tools/output.sh"
