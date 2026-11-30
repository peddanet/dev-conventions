"""Tests of templates/pytest_progress.py (bundle)."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

TEMPLATES = Path(__file__).resolve().parents[1] / "templates"

CONFTEST = '''import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
pytest_plugins = ["pytest_progress"]
'''


def run(tmp_path: Path, **extra: str) -> subprocess.CompletedProcess[str]:
    """Run pytest on a small project that loads the plugin from tests/conftest.py.

    Args:
        tmp_path: Temporary directory.
        **extra: Additional environment variables.

    Returns:
        The finished process.
    """
    (tmp_path / "tools").mkdir(exist_ok=True)
    (tmp_path / "tests").mkdir(exist_ok=True)
    shutil.copy2(TEMPLATES / "pytest_progress.py", tmp_path / "tools" / "pytest_progress.py")
    (tmp_path / "tests" / "conftest.py").write_text(CONFTEST)
    (tmp_path / "tests" / "test_demo.py").write_text(
        "import time\n\n" + "".join(f"def test_{i}():\n    time.sleep(0.0{i})\n\n" for i in range(5)))
    env = dict(os.environ)
    env.pop("FORCE_COLOR", None)
    env.update(NO_COLOR="1", **extra)
    return subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"],
                          cwd=tmp_path, env=env, text=True, capture_output=True, check=False,
                          timeout=300)


def test_progress_lines_in_a_pipe(tmp_path: Path) -> None:
    """In a pipe: lines without carriage return, the last one at 100 %, slowest tests listed.

    Args:
        tmp_path: Temporary directory (fixture).
    """
    done = run(tmp_path)
    assert done.returncode == 0, done.stdout + done.stderr
    assert "100 %    5/5" in done.stdout and "\r" not in done.stdout
    assert "Slowest tests:" in done.stdout and "test_demo.py::test_4" in done.stdout
    assert "\x1b[" not in done.stdout


def test_switched_off(tmp_path: Path) -> None:
    """PYTEST_PROGRESS=0 leaves the pytest output alone.

    Args:
        tmp_path: Temporary directory (fixture).
    """
    done = run(tmp_path, PYTEST_PROGRESS="0")
    assert done.returncode == 0 and "Slowest tests:" not in done.stdout and "█" not in done.stdout


def test_last_column_is_the_running_module(tmp_path: Path) -> None:
    """The bar names the module of the test that finished last; the summary the slowest modules.

    Args:
        tmp_path: Temporary directory (fixture).
    """
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_slow.py").write_text("import time\n\ndef test_slow():\n    time.sleep(0.3)\n")
    (tmp_path / "tests" / "test_zfast.py").write_text("def test_fast():\n    pass\n")
    done = run(tmp_path)
    assert done.returncode == 0, done.stdout + done.stderr
    last = [line for line in done.stdout.splitlines() if "100 %" in line][0]
    assert last.endswith("tests/test_zfast.py")
    assert "Slowest modules (sum of their tests):" in done.stdout


def test_bar_under_xdist(tmp_path: Path) -> None:
    """With pytest-xdist the controller draws the bar and counts every test once.

    Args:
        tmp_path: Temporary directory (fixture).
    """
    pytest.importorskip("xdist")
    done = run(tmp_path, PYTEST_ADDOPTS="-n 2")
    assert done.returncode == 0, done.stdout + done.stderr
    assert "100 %    5/5" in done.stdout and done.stdout.count("Slowest tests:") == 1


def test_xdist_stays_quiet(tmp_path: Path) -> None:
    """Under pytest-xdist: no "bringing up nodes..." and no fork warning of the worker's threads.

    Args:
        tmp_path: Temporary directory (fixture).
    """
    pytest.importorskip("xdist")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_fork.py").write_text(
        "import os\n\ndef test_fork():\n    pid = os.fork()\n    if pid == 0:\n        os._exit(0)\n"
        "    os.waitpid(pid, 0)\n")
    done = run(tmp_path, PYTEST_ADDOPTS="-n 2")
    assert done.returncode == 0, done.stdout + done.stderr
    assert "bringing up nodes" not in done.stdout and "workers [" not in done.stdout
    assert "multi-threaded" not in done.stdout and "100 %    6/6" in done.stdout
