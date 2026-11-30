"""Tests of manifests/*.sha256 and templates/bundle_tests.py (bundle)."""

from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {  # project path -> bundle path, per platform
    "github": {"tools/release.sh": "tools/github/release.sh",
               "tests/test_release_tools.py": "tests/test_release_tools_github.py"},
    "forgejo": {"tools/release.sh": "tools/release.sh",
                "tests/test_release_tools.py": "tests/test_release_tools.py"},
}
COMMON = {"tools/output.sh": "tools/output.sh", "tools/answers.sh": "tools/answers.sh",
          "tools/same-code.sh": "tools/same-code.sh",
          "tools/review.sh": "tools/review.sh", "tools/pytest_progress.py": "templates/pytest_progress.py",
          "tools/bundle_tests.py": "templates/bundle_tests.py", "tests/test_review.py": "tests/test_review.py"}


def test_manifests_are_current() -> None:
    """Every manifest lists exactly its files with the SHA-256 of the bundle file (manifests/make.sh)."""
    for platform, own in SOURCES.items():
        expected = {name: hashlib.sha256((ROOT / source).read_bytes()).hexdigest()
                    for name, source in (COMMON | own).items()}
        lines = (ROOT / "manifests" / f"{platform}.sha256").read_text(encoding="utf-8").splitlines()
        listed = {line.split(maxsplit=1)[1]: line.split(maxsplit=1)[0] for line in lines if line}
        assert listed == expected, f"manifests/{platform}.sha256 is out of date - run manifests/make.sh"


def run(work: Path, **extra: str) -> subprocess.CompletedProcess[str]:
    """Run pytest in a small project that loads the plugin.

    Args:
        work: Project directory.
        **extra: Additional environment variables.

    Returns:
        The finished process.
    """
    env = dict(os.environ)
    env.pop("CHECK_BUNDLE_TESTS", None)
    env.update(NO_COLOR="1", **extra)
    return subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-rs", "tests"],
                          cwd=work, env=env, text=True, capture_output=True, check=False, timeout=300)


def test_unchanged_bundle_tests_are_skipped(tmp_path: Path) -> None:
    """Listed and unchanged: the bundle test is skipped; changed or forced: it runs.

    Args:
        tmp_path: Temporary directory (fixture).
    """
    (tmp_path / "tools").mkdir()
    (tmp_path / "tests").mkdir()
    (tmp_path / "pyproject.toml").write_text("[project]\nname = 'demo'\n")
    shutil.copy2(ROOT / "templates" / "bundle_tests.py", tmp_path / "tools" / "bundle_tests.py")
    (tmp_path / "tests" / "conftest.py").write_text(
        "import sys\nfrom pathlib import Path\n\n"
        "sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))\n"
        "pytest_plugins = ['bundle_tests']\n")
    (tmp_path / "tests" / "test_bundle.py").write_text("def test_bundle():\n    pass\n")
    (tmp_path / "tests" / "test_own.py").write_text("def test_own():\n    pass\n")
    listed = ("tests/test_bundle.py", "tools/bundle_tests.py")
    (tmp_path / "tools" / "bundle.sha256").write_text("".join(
        f"{hashlib.sha256((tmp_path / name).read_bytes()).hexdigest()}  {name}\n" for name in listed))
    done = run(tmp_path)
    assert "1 passed, 1 skipped" in done.stdout and "bundle files unchanged" in done.stdout, done.stdout
    assert "2 passed" in run(tmp_path, CHECK_BUNDLE_TESTS="1").stdout
    (tmp_path / "tools" / "bundle_tests.py").write_text(
        (tmp_path / "tools" / "bundle_tests.py").read_text() + "# changed\n")
    assert "2 passed" in run(tmp_path).stdout
