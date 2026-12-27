"""Relative links and anchors of the documentation resolve (dev-conventions bundle v33).

Copied byte for byte to tools/docs_links.py; used by docs_state.py. Checked
are README.md and docs/*.md: the target of every relative link and image
exists, and an anchor names a heading or an explicit id of its target.
Addresses with a scheme (https:, mailto:) are not opened - a gate must not
depend on the network. Code blocks and code spans are ignored.
"""
from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import unquote

FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
HEADING = re.compile(r"^#{1,6}\s+(.*?)\s*#*\s*$")
EXPLICIT = re.compile(r"\{[^}]*#([\w:.-]+)[^}]*\}|<[^>]*\b(?:id|name)=\"([^\"]+)\"")
TARGET = re.compile(r"\]\(\s*(<[^>]*>|[^)\s]+)|^\s*\[[^\]]+\]:\s+(\S+)|<[^>]*\b(?:href|src)=\"([^\"]+)\"")
SCHEME = re.compile(r"^(?:[a-zA-Z][a-zA-Z0-9+.-]*:|//)")


def prose(text: str) -> list[str]:
    """Blank out the fenced code blocks of a Markdown text.

    Args:
        text: Markdown.

    Returns:
        The lines; those of code blocks are empty, so line numbers stay.
    """
    out, fence = [], ""
    for line in text.splitlines():
        found = FENCE.match(line)
        if fence:
            if found and found.group(1).startswith(fence) and not line.strip(" `~"):
                fence = ""
            out.append("")
        elif found:
            fence = found.group(1)
            out.append("")
        else:
            out.append(line)
    return out


def anchors(text: str) -> set[str]:
    """Collect the anchors of a Markdown text as GitHub and pandoc build them.

    Args:
        text: Markdown.

    Returns:
        Explicit ids and the identifiers of all headings; a repeated heading
        gets -1, -2, ...
    """
    out: set[str] = set()
    seen: dict[str, int] = {}
    for line in prose(text):
        out.update(first or second for first, second in EXPLICIT.findall(line))
        heading = HEADING.match(line)
        if not heading:
            continue
        title = re.sub(r"\s*\{[^}]*\}$", "", heading.group(1))
        title = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", title).lower()
        github = re.sub(r"[^\w\- ]", "", title).replace(" ", "-")
        pandoc = re.sub(r"\s+", "-", re.sub(r"[^\w\-. ]", "", title).strip())
        for slug in dict.fromkeys((github, re.sub(r"^[^a-z]+", "", pandoc))):
            count = seen.get(slug, 0)
            seen[slug] = count + 1
            out.add(f"{slug}-{count}" if count else slug)
    return out


def broken_links(root: Path) -> list[str]:
    """Check every relative link of README.md and docs/*.md.

    Args:
        root: Repository root.

    Returns:
        One line per link whose file or anchor does not exist.
    """
    out = []
    for file in [root / "README.md", *sorted((root / "docs").glob("*.md"))]:
        if not file.is_file():
            continue
        for number, line in enumerate(prose(file.read_text(encoding="utf-8")), 1):
            for groups in TARGET.findall(re.sub(r"`[^`]*`", "", line)):
                target = "".join(groups).strip("<>")
                if SCHEME.match(target):
                    continue
                path, _, anchor = unquote(target).partition("#")
                path = path.split("?", 1)[0]
                goal = file if not path else root / path[1:] if path.startswith("/") else file.parent / path
                where = f"{file.relative_to(root)}:{number}: link {target}"
                if not goal.exists():
                    out.append(f"{where}: the file does not exist - correct the link")
                elif anchor and goal.suffix == ".md" and anchor not in anchors(goal.read_text(encoding="utf-8")):
                    out.append(f"{where}: no such heading or id - correct the anchor")
    return out
