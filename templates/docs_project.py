"""What the documentation checks must know about this project (dev-conventions bundle v33).

Copy to tools/docs_project.py and edit it; the other documentation files of
the bundle (docs_state.py, docs_names.py, docs_links.py, docs_change.py,
build_docs.sh, tests/test_docs_current.py) are copied byte for byte and read everything
project specific from here (handover chapter 16). A reference that is set
but cannot be checked is reported, so an unedited copy fails the test.
"""
from __future__ import annotations

import argparse

# Name of the Python package below src/ and of the shell command.
PACKAGE = "demo_tool"
COMMAND = "demo-tool"

# Documents: name -> Markdown files, the first one names the document.
DOCUMENTS: dict[str, tuple[str, ...]] = {
    "user": ("docs/user.md",),
    "developer": ("docs/developer.md",),
}
# Living documents follow every release: no release number and no date in their title block.
# A document that is not listed here describes one past state and says so in its title.
LIVING: tuple[str, ...] = ("user", "developer")
# Documents with a committed PDF next to their first Markdown file.
PDF: tuple[str, ...] = ()
# Further pandoc options per document; fonts and geometry belong into the front matter.
PANDOC: dict[str, tuple[str, ...]] = {}
# Folder of the diagram sources (.mmd, .svg) and their PNG files.
IMAGES = "docs/images"

# The document in which every name of a kind must appear; "" = the project has none of them.
REFERENCE = {
    "modules": "docs/developer.md",
    "classes": "docs/developer.md",
    "commands": "docs/user.md",
    "options": "docs/user.md",
    "keys": "docs/user.md",
}
# "public" (no leading underscore) or "all".
CLASSES = "public"
# Sample that equals the built-in configuration template (handover chapter 2, rule 10).
CONFIG_SAMPLE = "examples/config.ini.sample"


def command_line() -> argparse.ArgumentParser | str | None:
    """Name the command line whose commands and options must be documented.

    To be filled in: return the argument parser of the program, or the text
    of its ``--help`` (shell tools: only the options are read).
    """
    return None


def generated() -> dict[str, str]:
    """Render every generated file without writing it.

    The text must not depend on the Python version or on the release number.

    Returns:
        Mapping of the path below the repository root to the content.
    """
    return {}
