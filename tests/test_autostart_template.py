"""Tests of templates/autostart.desktop (bundle v35, handover chapter 2, rule 16).

The generator of systemd that turns autostart entries into user units runs when the user manager
starts. With an encrypted home folder this can be before the folder is unlocked; an entry whose
program lies in it is then left out. The tests run the real generator, where it is installed, on
folders of their own: with the home folder present and with the home folder missing (locked).
"""
from __future__ import annotations

import configparser
import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "templates" / "autostart.desktop"
GENERATOR = Path("/usr/lib/systemd/user-generators/systemd-xdg-autostart-generator")
needs_generator = pytest.mark.skipif(not GENERATOR.exists(), reason="systemd-xdg-autostart-generator is not installed")


def filled(tool: str) -> str:
    """Return the template with its placeholders replaced.

    Args:
        tool: Name of the invented tool.

    Returns:
        Text of the autostart entry.
    """
    text = TEMPLATE.read_text(encoding="utf-8")
    return text.replace("<tool>", tool).replace("<package>", "demo").replace("<arguments>", "--tray")


def exec_line(text: str) -> str:
    """Return the value of Exec= of an autostart entry.

    Args:
        text: Text of the entry.

    Returns:
        The command line.
    """
    parser = configparser.ConfigParser(interpolation=None)
    parser.read_string(text)
    return parser["Desktop Entry"]["exec"]


def units(tmp_path: Path, entries: dict[str, str], locked: bool) -> list[str]:
    """Run the generator of systemd over invented folders.

    Args:
        tmp_path: Temporary folder of the test.
        entries: File name and text of the entries in the machine-wide autostart folder.
        locked: True leaves the home folder out, as before the unlocking.

    Returns:
        Names of the units that the generator wrote.
    """
    home, machine, out = tmp_path / "home", tmp_path / "xdg", tmp_path / "out"
    (machine / "autostart").mkdir(parents=True)
    for name, text in entries.items():
        (machine / "autostart" / name).write_text(text, encoding="utf-8")
    if not locked:
        tool = home / ".local" / "bin" / "demo-tool"
        tool.parent.mkdir(parents=True)
        tool.write_text("#!/bin/sh\necho \"started $*\"\n", encoding="utf-8")
        tool.chmod(0o755)
    folders = [out / name for name in ("normal", "early", "late")]
    for folder in folders:
        folder.mkdir(parents=True)
    environment = {"HOME": str(home), "PATH": os.defpath, "XDG_CONFIG_HOME": str(home / ".config"),
                   "XDG_CONFIG_DIRS": str(machine), "XDG_RUNTIME_DIR": str(tmp_path)}
    subprocess.run([str(GENERATOR), *map(str, folders)], env=environment, check=True, timeout=300,
                   capture_output=True)
    return sorted(path.name for path in folders[2].glob("*.service"))


def test_entry_names_no_program_of_the_home_folder() -> None:
    """Exec starts a program outside the home folder; TryExec and Path are absent."""
    text = filled("demo-tool")
    assert exec_line(text).startswith("/bin/sh -c ")
    assert not any(line.startswith(("TryExec", "Path")) for line in text.splitlines())
    assert not [line for line in text.splitlines() if "<" in line]


@needs_generator
@pytest.mark.parametrize("locked", [True, False])
def test_unit_exists_with_locked_and_unlocked_home(tmp_path: Path, locked: bool) -> None:
    """The template gives a unit in both states; its name escapes the hyphen of the tool."""
    assert units(tmp_path, {"demo-tool.desktop": filled("demo-tool")}, locked) == [
        "app-demo\\x2dtool@autostart.service"]


@needs_generator
def test_direct_path_into_a_locked_home_gives_no_unit(tmp_path: Path) -> None:
    """The reason for /bin/sh: a machine-wide entry whose Exec points into the locked home is left out."""
    direct = f"[Desktop Entry]\nType=Application\nName=x\nExec={tmp_path}/home/.local/bin/demo-tool\n"
    assert not units(tmp_path, {"direct.desktop": direct}, locked=True)


@needs_generator
def test_the_shell_line_starts_the_tool(tmp_path: Path) -> None:
    """The command line of the template starts the tool of the home folder with its arguments."""
    units(tmp_path, {}, locked=False)
    script = exec_line(filled("demo-tool")).removeprefix('/bin/sh -c "').removesuffix('"')
    done = subprocess.run(["/bin/sh", "-c", script], env={"HOME": str(tmp_path / "home"), "PATH": os.defpath},
                          capture_output=True, text=True, check=True, timeout=300)
    assert done.stdout == "started --tray\n"
