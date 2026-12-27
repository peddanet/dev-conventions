#!/usr/bin/env python3
"""A change that is announced must be documented (dev-conventions bundle v33).

Copied byte for byte to tools/docs_change.py; used by docs_state.py. The
other checks compare the documentation with the code as it is; this one looks
at each change since the newest release tag. A change is one merge into the
integration branch, or the commits of the present branch together with what
is not committed yet; later changes without an entry count as its follow-up,
so a forgotten answer can be given afterwards. When a change adds lines under "### Added" or
"### Changed" of CHANGELOG.md, it must also

* change a file below docs/ or README.md, and
* say whether it holds a load-bearing decision: add a record
  docs/decisions/NNNN-<subject>.md or name one.

Exceptions and names of records stand as comments in the same section of
CHANGELOG.md, each on its own line. They are part of the tree - so the check
cache, a rebase and git am keep them, and the review shows them:

    <!-- docs: none - <reason> -->
    <!-- decision: 0007 -->
    <!-- decision: none - <reason> -->

Changes made before this file was in the repository are not checked.

Usage::

    python3 tools/docs_change.py          # since the newest release tag
    python3 tools/docs_change.py REF      # since REF, older changes included
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess  # nosec B404 - runs git with argument lists, no shell
import sys
from collections import Counter
from pathlib import Path

CHANGELOG = "CHANGELOG.md"
SECTIONS = ("Added", "Changed")
MARKER = "tools/docs_change.py"
RECORD = re.compile(r"docs/decisions/(\d{4})-[^/]+\.md")
COMMENT = re.compile(r"^<!--\s*(docs|decision):\s*(.*?)\s*-->$")
REASON = re.compile(r"none\s+-\s+\S.*")


class DocsChange:
    """Checks the changes since a release for their documentation.

    Attributes:
        root: Repository root.
        since: Ref to start from; empty for the newest release tag.
    """

    def __init__(self, root: Path, since: str = ""):
        """Remember the repository.

        Args:
            root: Repository root.
            since: Ref to start from; empty for the newest release tag.
        """
        self.root = root
        self.since = since

    def _git(self, *args: str, check: bool = True) -> str:
        """Run git in the repository, without the variables a hook inherits.

        Args:
            args: Arguments of git.
            check: Raise when git fails; otherwise a failure gives "".

        Returns:
            Standard output.
        """
        env = {key: value for key, value in os.environ.items()
               if key not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_PREFIX")}
        tool = shutil.which("git") or "git"
        done = subprocess.run([tool, "-C", str(self.root), *args], env=env, text=True,  # nosec B603
                              encoding="utf-8", errors="replace", capture_output=True, check=False)
        if done.returncode and check:
            raise RuntimeError(f"git {' '.join(args)}: {done.stderr.strip()}")
        return "" if done.returncode else done.stdout

    def _text(self, ref: str, path: str) -> str:
        """Read a file of a commit or of the working copy.

        Args:
            ref: Commit or tree; empty for the working copy.
            path: Path below the root.

        Returns:
            The content; empty when the file does not exist there.
        """
        if ref:
            return self._git("show", f"{ref}:{path}", check=False)
        file = self.root / path
        return file.read_text(encoding="utf-8") if file.is_file() else ""

    def changes(self) -> list[tuple[str, str]]:
        """List the changes since the start.

        Returns:
            Pairs (before, after) of refs, newest first; an empty "after" is
            the working copy.
        """
        if self._git("rev-parse", "--is-shallow-repository").strip() == "true":
            raise RuntimeError("shallow clone: the changes since the last release are not visible - "
                               "git fetch --unshallow --tags (CI: fetch-depth: 0)")
        start = self.since or self._git("describe", "--tags", "--abbrev=0", "--match", "v[0-9]*",
                                        check=False).strip()
        lines = self._git("log", "--first-parent", "--format=%H %P", f"{start}..HEAD" if start else "HEAD")
        out: list[tuple[str, str]] = []
        after, before = "", "HEAD"                      # the run of plain commits being collected
        for line in lines.splitlines():
            commit, *parents = line.split()
            parent = parents[0] if parents else self._git("hash-object", "-t", "tree", os.devnull).strip()
            if len(parents) > 1:
                out += [(before, after)] if before != after else []
                out.append((parent, commit))
                after = parent
            before = parent
        return out + ([(before, after)] if before != after else [])

    def files(self, before: str, after: str) -> dict[str, str]:
        """List the files a change touches.

        Args:
            before: Ref before the change.
            after: Ref after it; empty for the working copy.

        Returns:
            Mapping of the path to git's status letter (A, M, D).
        """
        refs = [before, after] if after else [before]
        parts = self._git("diff", "--name-status", "--no-renames", "-z", *refs).split("\0")
        out = dict(zip(parts[1::2], parts[0::2]))
        if not after:
            new = self._git("ls-files", "--others", "--exclude-standard", "-z").split("\0")
            out.update((path, "A") for path in new if path)
        return out

    @staticmethod
    def announced(text: str) -> tuple[Counter[str], Counter[tuple[str, str]]]:
        """Read the entries and the declarations of a changelog.

        Args:
            text: Content of CHANGELOG.md.

        Returns:
            The entries under :data:`SECTIONS` and the declarations as
            (kind, value), each with its number of occurrences.
        """
        entries: Counter[str] = Counter()
        declared: Counter[tuple[str, str]] = Counter()
        section = ""
        for line in text.splitlines():
            if line.startswith("#"):
                section = line[4:].strip() if line.startswith("### ") else ""
            elif section in SECTIONS and line.startswith("- "):
                entries[line] += 1
            elif found := COMMENT.match(line.strip()):
                declared[(found.group(1), found.group(2))] += 1
        return entries, declared

    def _added(self, before: str, after: str) -> tuple[list[str], list[tuple[str, str]]]:
        """Compare the changelog before and after a change.

        Args:
            before: Ref before the change.
            after: Ref after it; empty for the working copy.

        Returns:
            The new entries and the new declarations.
        """
        old, new = (self.announced(self._text(ref, CHANGELOG)) for ref in (before, after))
        return list(new[0] - old[0]), list(new[1] - old[1])

    def _missing(self, before: str, after: str) -> list[str]:
        """Say what an announced change lacks.

        Args:
            before: Ref before the change.
            after: Ref after it; empty for the working copy.

        Returns:
            One sentence per missing part.
        """
        files = self.files(before, after)
        declared = self._added(before, after)[1]
        out = [f"'{kind}: {value}' is not valid - write 'none - <reason>'" for kind, value in declared
               if not REASON.fullmatch(value) and not (kind == "decision" and re.fullmatch(r"\d{4}", value))]
        if not any(path.startswith("docs/") or path == "README.md" for path in files) \
                and not any(kind == "docs" for kind, _ in declared):
            out.append("no file below docs/ and not README.md changed - update the documentation "
                       "or add '<!-- docs: none - <reason> -->' below the entry")
        named = [value for kind, value in declared if kind == "decision"]
        if not named and not any(RECORD.fullmatch(path) and status == "A" for path, status in files.items()):
            out.append("no word on the decision - add docs/decisions/NNNN-<subject>.md or "
                       "'<!-- decision: NNNN|none - <reason> -->' below the entry")
        paths = self._git("ls-tree", "-r", "--name-only", after or "HEAD", "docs/decisions/").splitlines()
        records = {found.group(1) for path in [*paths, *files] if (found := RECORD.fullmatch(path))}
        out += [f"decision {value}: docs/decisions/{value}-*.md does not exist"
                for value in named if value.isdigit() and value not in records]
        return out

    def problems(self) -> list[str]:
        """Check every change.

        Returns:
            One line per missing part of a change.
        """
        out = []
        end: str | None = None                          # last follow-up of the change being looked at
        for before, after in self.changes():
            end = after if end is None else end
            if not self._added(before, after)[0]:
                continue
            if self.since or self._text(after, MARKER):
                name = self._git("log", "-1", "--format=%h %s", after).strip() if after else "this branch"
                out += [f"{CHANGELOG}: {name}: {text}" for text in self._missing(before, end)]
            end = None
        return out


if __name__ == "__main__":
    FOUND = DocsChange(Path(__file__).resolve().parents[1], *sys.argv[1:2]).problems()
    print("\n".join(FOUND) or "every announced change is documented")
    sys.exit(1 if FOUND else 0)
