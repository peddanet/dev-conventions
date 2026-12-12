#!/usr/bin/env python3
"""Our quality gates on our own lines of a fork (template, bundle v31, handover chapter 14).

Used by ``check.sh`` of a fork when the upstream project has no checks of its
own (``UPSTREAM_CHECKS=no``). Upstream's rules still win: its code is never
reformatted and its findings never fail our push. The gates of chapter 5 run
on every file we changed since the merge base with the upstream branch, and
only the findings in lines we added count. A file we created consists of
added lines only, so it is checked in full.

Usage::

    own_gates.py GATE [--repo PATH] [--since REF]

GATE is one of:

* ``format``   pycodestyle, line length 120;
* ``lint``     pylint, line length 120 (``import-error`` off: the fork's
               dependencies need not be installed for the gates);
* ``types``    mypy (``--ignore-missing-imports``, ``--follow-imports=silent``);
* ``security`` bandit;
* ``shell``    shellcheck of our changed shell scripts.

Every finding is printed as ``path:line: tool: message``; findings in
upstream's lines of the same files are only counted in the last line, which
is the fact ``check.sh`` shows. When the repository shares no history with
REF (an orphan branch), every tracked file is ours.

Exit codes: 0 no finding in our lines, 1 findings in our lines, 2 usage
error or a missing tool (a gate must never pass because its tool is missing).

Runs as a normal user; it only reads the working copy.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess  # nosec B404 - runs git and the checkers with argument lists, no shell
import sys

MAX_LINE = 120
PYTHON = (".py",)
SHELL = (".sh", ".bash")
INSTALL = {
    "pycodestyle": "pip install pycodestyle",
    "pylint": "pip install pylint",
    "mypy": "pip install mypy",
    "bandit": "pip install bandit",
    "shellcheck": "sudo apt install shellcheck",
}
FINDING = re.compile(r"^(?P<path>[^:\n]+):(?P<line>\d+):(?:\d+:)?\s*(?P<text>.*)$")


class MissingTool(Exception):
    """A checker the gate needs is not installed."""


def git(repo: str, *args: str) -> str:
    """Run git in the repository.

    Args:
        repo: Repository root.
        *args: git arguments.

    Returns:
        Standard output.
    """
    tool = shutil.which("git") or "git"
    return subprocess.run([tool, "-C", repo, *args], capture_output=True, text=True,  # nosec B603
                          errors="surrogateescape", check=True).stdout


def own_lines(repo: str, since: str) -> dict[str, set[int] | None]:
    """Return our files and the lines we added to them.

    Args:
        repo: Repository root.
        since: Upstream branch; our work is everything since the merge base with it.

    Returns:
        Path -> numbers of the added lines; None means the whole file is ours
        (new untracked file, or no common history with ``since``).
    """
    try:
        base = git(repo, "merge-base", since, "HEAD").strip()
    except subprocess.CalledProcessError:
        print(f"no common history with {since} - every tracked file is ours")
        return {path: None for path in git(repo, "ls-files").splitlines()}
    changed: dict[str, set[int] | None] = {}
    path = ""
    for line in git(repo, "diff", "-U0", "--no-color", "--diff-filter=AM", base).splitlines():
        if line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else ""
            if path:
                changed[path] = set()
        elif line.startswith("@@") and path:
            start, _, count = line.split(" ")[2][1:].partition(",")
            lines = changed[path]
            if lines is not None:
                lines.update(range(int(start), int(start) + (int(count) if count else 1)))
    for path in git(repo, "ls-files", "--others", "--exclude-standard").splitlines():
        changed[path] = None
    return {path: lines for path, lines in changed.items() if lines is None or lines}


def command(gate: str, files: list[str]) -> list[str]:
    """Build the command line of a gate.

    Args:
        gate: Name of the gate.
        files: Files to check, relative to the repository.

    Returns:
        Argument list.

    Raises:
        MissingTool: The checker is not installed.
    """
    name = {"format": "pycodestyle", "lint": "pylint", "types": "mypy", "security": "bandit",
            "shell": "shellcheck"}[gate]
    tool = shutil.which(name)
    if tool is None:
        raise MissingTool(f"{name} is missing - {INSTALL[name]}")
    options = {
        "format": [f"--max-line-length={MAX_LINE}"],
        "lint": [f"--max-line-length={MAX_LINE}", "--disable=import-error", "--score=n",
                 "--msg-template={path}:{line}: {msg_id} {msg}"],
        "types": ["--ignore-missing-imports", "--follow-imports=silent", "--no-error-summary",
                  "--no-color-output"],
        "security": ["-q", "-f", "custom", "--msg-template", "{relpath}:{line}: {test_id} {msg}"],
        "shell": ["-f", "gcc"],
    }[gate]
    return [tool, *options, *files]


def run(repo: str, gate: str, since: str) -> int:
    """Run one gate on our own lines and print the findings.

    Args:
        repo: Repository root.
        gate: Name of the gate.
        since: Upstream branch.

    Returns:
        Exit code (0, 1 or 2).
    """
    suffixes = SHELL if gate == "shell" else PYTHON
    ours = {path: lines for path, lines in own_lines(repo, since).items()
            if path.endswith(suffixes) and os.path.isfile(os.path.join(repo, path))}
    if not ours:
        print(f"no own {'shell' if gate == 'shell' else 'Python'} changes - nothing to check")
        return 0
    try:
        argv = command(gate, sorted(ours))
    except MissingTool as error:
        print(error)
        return 2
    done = subprocess.run(argv, cwd=repo, capture_output=True, text=True,  # nosec B603
                          errors="replace", check=False)
    counted, upstream = [], 0
    for line in (done.stdout + done.stderr).splitlines():
        found = FINDING.match(line.strip())
        if found is None:
            continue
        path = os.path.normpath(found.group("path"))
        if path not in ours:
            continue
        lines = ours[path]
        if lines is None or int(found.group("line")) in lines:
            counted.append(f"{path}:{found.group('line')}: {argv[0].rsplit('/', 1)[-1]}: {found.group('text')}")
        else:
            upstream += 1
    for line in counted:
        print(line)
    note = f" ({upstream} in upstream's lines not counted)" if upstream else ""
    if counted:
        print(f"{len(counted)} finding(s) in own lines{note}")
        return 1
    print(f"{len(ours)} own file(s), no finding{note}")
    return 0


def main() -> int:
    """Command-line entry point.

    Returns:
        Exit code.
    """
    args = sys.argv[1:]
    gates = ("format", "lint", "types", "security", "shell")
    repo, since, gate = os.getcwd(), "upstream/main", ""
    while args:
        if args[0] in ("--repo", "--since") and len(args) > 1:
            if args[0] == "--repo":
                repo = os.path.abspath(args[1])
            else:
                since = args[1]
            args = args[2:]
        elif args[0] in gates and not gate:
            gate, args = args[0], args[1:]
        else:
            gate = ""
            break
    if not gate or args:
        print(f"usage: own_gates.py {{{'|'.join(gates)}}} [--repo PATH] [--since REF]", file=sys.stderr)
        return 2
    return run(repo, gate, since)


if __name__ == "__main__":
    sys.exit(main())
