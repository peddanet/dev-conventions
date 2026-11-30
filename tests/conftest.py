"""pytest setup of the bundle's own tests: the progress plugin of templates/ (bundle v27).

Projects load their copy from tools/ (templates/pytest_progress.py); the
bundle itself loads the template, so its own test run looks the same.
PYTEST_PROGRESS=0 switches the plugin off.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "templates"))
pytest_plugins = ["pytest_progress"]
