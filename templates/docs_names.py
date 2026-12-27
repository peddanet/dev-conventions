"""Every name a reader may look up is in the documentation (dev-conventions bundle v33).

Copied byte for byte to tools/docs_names.py; used by docs_state.py. Reads the
modules and classes from the source, commands and options from the command
line and the keys from the configuration sample, and looks for each of them
as a whole word in the document that tools/docs_project.py names for its kind.
"""
from __future__ import annotations

import argparse
import ast
import re
from pathlib import Path
from typing import Any

# content of a fenced code block or of a code span
CODE = re.compile(r"^(?:```|~~~)[^\n]*\n(.*?)^(?:```|~~~)|`([^`\n]+)`", re.MULTILINE | re.DOTALL)


class DocsNames:
    """Compares the names of a project with its reference documents.

    Attributes:
        root: Repository root.
        project: The module docs_project (or an object with the same names).
    """

    def __init__(self, project: Any, root: Path):
        """Remember the project.

        Args:
            project: The module docs_project (or an object with the same names).
            root: Repository root.
        """
        self.project = project
        self.root = root

    def _text(self, path: str) -> str:
        """Read a text file below the root.

        Args:
            path: Path relative to the root.

        Returns:
            The content; empty when the file is missing.
        """
        file = self.root / path
        return file.read_text(encoding="utf-8") if file.is_file() else ""

    def modules(self) -> list[str]:
        """List the modules of the package.

        Returns:
            Sorted paths relative to the root, without ``__init__`` and ``__main__``.
        """
        files = (self.root / "src" / self.project.PACKAGE).rglob("*.py")
        return sorted(str(file.relative_to(self.root)) for file in files
                      if file.name not in ("__init__.py", "__main__.py"))

    def classes(self) -> list[str]:
        """List the classes defined at module level.

        Returns:
            Sorted class names; private ones only with ``CLASSES = "all"``.
        """
        found: set[str] = set()
        for module in self.modules():
            tree = ast.parse(self._text(module))
            found.update(node.name for node in tree.body if isinstance(node, ast.ClassDef))
        return sorted(name for name in found if self.project.CLASSES == "all" or not name.startswith("_"))

    def command_line(self) -> tuple[list[str], list[str]] | None:
        """Read commands and options from the argument parser or the help text.

        Returns:
            ``(commands, options)`` - the subcommands and every long option
            that the help shows - or None when the project names no source.
        """
        source = self.project.command_line()
        if source is None:
            return None
        if isinstance(source, str):
            return [], sorted(set(re.findall(r"(?<![\w-])--[a-z][\w-]*", source)) - {"--help"})
        commands: dict[str, argparse.ArgumentParser] = {}
        parsers = [source]
        options: set[str] = set()
        while parsers:
            for action in parsers.pop()._actions:                # pylint: disable=protected-access  # no public way
                if isinstance(action, argparse._SubParsersAction):   # pylint: disable=protected-access  # as above
                    commands.update(action.choices)
                    parsers += action.choices.values()
                elif action.help != argparse.SUPPRESS:
                    options.update(text for text in action.option_strings if text.startswith("--"))
        return sorted(commands), sorted(options - {"--help"})

    def _unnamed(self, kind: str, wanted: dict[str, str], code: bool = False) -> list[str]:
        """Look for names that their reference document does not hold.

        Args:
            kind: Key of ``REFERENCE``.
            wanted: Mapping of what is reported to the pattern that finds it.
            code: Only code spans and code blocks count.

        Returns:
            One line per missing name.
        """
        path = self.project.REFERENCE.get(kind, "")
        text = self._text(path)
        if path and not text:
            return [f"{path}: missing, but the reference for {kind} (tools/docs_project.py)"]
        if code:
            text = "\n".join("".join(found) for found in CODE.findall(text))
        return [f"{path}: {name} is not described" for name, pattern in wanted.items()
                if path and not re.search(pattern, text)]

    def names(self) -> list[str]:
        """Look for modules, classes, commands and options that no document names.

        Returns:
            One line per missing name.
        """
        out = self._unnamed("modules", {f"module {path}": rf"(?<![\w.-]){re.escape(Path(path).name)}\b"
                                        for path in self.modules()})
        out += self._unnamed("classes", {f"class {name}": rf"(?<![\w.]){name}\b" for name in self.classes()})
        found = self.command_line()
        if found is None:
            if self.project.REFERENCE.get("commands") or self.project.REFERENCE.get("options"):
                out.append("tools/docs_project.py: command_line() returns None - return the parser or the help text")
            return out
        program = re.escape(self.project.COMMAND)
        out += self._unnamed("commands", {
            f"command `{self.project.COMMAND} {name}`":
            rf"(?<![\w-])(?:{program} |alias(?:es)?:? `?){re.escape(name)}(?![\w-])" for name in found[0]})
        return out + self._unnamed("options", {f"option {name}": rf"(?<![\w-]){name}(?![\w-])" for name in found[1]})

    def keys(self) -> list[str]:
        """Look for configuration keys that no document names.

        Returns:
            One line per key of the sample, commented-out ones without a
            space after the comment sign included. A key is often a plain
            word (``delay``), so only `` `key` ``, ``key =`` and
            ``[section] key`` in code spans and code blocks count.
        """
        if not self.project.REFERENCE.get("keys"):
            return []
        sample = self._text(self.project.CONFIG_SAMPLE)
        found = re.findall(r"^[#;]?([A-Za-z_][\w.-]*)[ \t]*=", sample, re.MULTILINE)
        if not found:
            return [f"{self.project.CONFIG_SAMPLE}: no key found - set CONFIG_SAMPLE in tools/docs_project.py"]
        return self._unnamed("keys", {
            f"configuration key {key}": rf"(?m)(?:^\s*[#;]?|\]\s*|\.){re.escape(key)}\s*(?:=|$)"
            for key in dict.fromkeys(found)}, code=True)
