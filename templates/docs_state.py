#!/usr/bin/env python3
"""Tell whether the documentation still belongs to the code (dev-conventions bundle v33).

Copied byte for byte to tools/docs_state.py; everything project specific
stands in tools/docs_project.py. The checks (handover chapter 16):

* ``generated`` - generated files equal what their generator writes now.
* ``names`` - every module, class, command and option is named in the
  document that is its reference (docs_names.py).
* ``keys`` - every key of the configuration sample is named there too.
* ``images`` - every diagram source (``.mmd``, ``.svg``) was rendered to its
  ``.png`` in its present form (manifest ``sources.sha256``).
* ``pdf`` - every PDF was built from the committed Markdown and images; the
  build writes their SHA-256 into the subject field of the PDF.
* ``titles`` - no release number or date in the title block of a living
  document; it would be outdated with the next release.
* ``links`` - relative links and anchors resolve (docs_links.py).
* ``change`` - an announced change touches the documentation and says
  whether it holds a decision (docs_change.py).

The checks compare names and files. Whether a sentence is still true is a
matter of the review. ``tests/test_docs_current.py`` runs every check in the
gate ``tests``; ``tools/build_docs.sh`` brings the built files up to date.

Usage::

    python3 tools/docs_state.py              # list what is outdated (exit 1)
    python3 tools/docs_state.py generate     # write the generated files that differ
    python3 tools/docs_state.py stale        # image sources to render again (--all: every one)
    python3 tools/docs_state.py record       # write the manifest of the images
    python3 tools/docs_state.py stale-pdf    # documents to build again (--all: every one)
    python3 tools/docs_state.py pandoc NAME  # arguments of pandoc for a document, one per line
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
import zlib
from pathlib import Path
from typing import Any

from docs_change import DocsChange
from docs_links import broken_links
from docs_names import DocsNames

ROOT = Path(__file__).resolve().parents[1]
BUILD_HINT = "run tools/build_docs.sh and commit the result"


class DocsState:
    """Compares the documentation of a repository with its code.

    Attributes:
        root: Repository root.
        project: The module docs_project (or an object with the same names).
    """

    CHECKS = ("generated", "names", "keys", "images", "pdf", "titles", "links", "change")

    def __init__(self, project: Any, root: Path = ROOT):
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

    # --- generated files ---------------------------------------------------------

    def stale_generated(self) -> dict[str, str]:
        """Compare the generated files with the generator.

        Returns:
            Path and wanted content of every file that differs.
        """
        return {path: text for path, text in sorted(self.project.generated().items())
                if self._text(path) != text}

    def generated(self) -> list[str]:
        """Report the generated files that are outdated.

        Returns:
            One line per file.
        """
        return [f"{path}: differs from the output of its generator - {BUILD_HINT}"
                for path in self.stale_generated()]

    # --- names and keys ----------------------------------------------------------

    def names(self) -> list[str]:
        """Look for modules, classes, commands and options that no document names.

        Returns:
            One line per missing name.
        """
        return DocsNames(self.project, self.root).names()

    def keys(self) -> list[str]:
        """Look for configuration keys that no document names.

        Returns:
            One line per missing key.
        """
        return DocsNames(self.project, self.root).keys()

    # --- images ------------------------------------------------------------------

    def recorded(self) -> dict[str, str]:
        """Read the manifest of the rendered sources.

        Returns:
            Mapping of the source path to the SHA-256 its PNG was rendered from.
        """
        out = {}
        for line in self._text(f"{self.project.IMAGES}/sources.sha256").splitlines():
            digest, _, name = line.partition("  ")
            out[f"{self.project.IMAGES}/{name}"] = digest
        return out

    def image_sources(self) -> dict[str, str]:
        """Hash every diagram source that is rendered to a PNG.

        Returns:
            Mapping of the source path (relative to the root) to its
            SHA-256; an ``.svg`` counts when it has a PNG or a record.
        """
        recorded = self.recorded()
        files = sorted((self.root / self.project.IMAGES).glob("*"))
        return {path: hashlib.sha256(file.read_bytes()).hexdigest()
                for file in files for path in [str(file.relative_to(self.root))]
                if file.suffix == ".mmd"
                or file.suffix == ".svg" and (path in recorded or file.with_suffix(".png").is_file())}

    def stale_images(self) -> list[str]:
        """List the sources whose PNG is missing or older than the source.

        Returns:
            Source paths relative to the root.
        """
        recorded = self.recorded()
        return [path for path, digest in self.image_sources().items()
                if recorded.get(path) != digest
                or not (self.root / path).with_suffix(".png").is_file()]

    def record_images(self) -> None:
        """Write the manifest for the present sources (after rendering them)."""
        lines = [f"{digest}  {Path(path).name}\n" for path, digest in self.image_sources().items()]
        manifest = self.root / self.project.IMAGES / "sources.sha256"
        if lines or manifest.is_file():
            manifest.write_text("".join(lines), encoding="utf-8")

    def images(self) -> list[str]:
        """Compare the manifest with the diagram sources.

        Returns:
            One line per source that was not rendered in its present form,
            and per manifest entry without a source.
        """
        out = [f"{path}: its PNG was not rendered from this source - {BUILD_HINT}"
               for path in self.stale_images()]
        out += [f"{self.project.IMAGES}/sources.sha256: {path} is listed but does not exist - {BUILD_HINT}"
                for path in sorted(set(self.recorded()) - set(self.image_sources()))]
        return out

    # --- PDF ---------------------------------------------------------------------

    def pdf_file(self, name: str) -> Path:
        """Return the path of the PDF of a document.

        Args:
            name: Key of ``DOCUMENTS``.

        Returns:
            The path of its first Markdown file with the suffix ``.pdf``.
        """
        return (self.root / self.project.DOCUMENTS[name][0]).with_suffix(".pdf")

    def stamp(self, name: str) -> str:
        """Compute the stamp of a document: its Markdown, images and pandoc options.

        Args:
            name: Key of ``DOCUMENTS``.

        Returns:
            ``source-sha256: <hash>``, the subject field its PDF must carry.
        """
        digest = hashlib.sha256()
        images = set()
        for source in self.project.DOCUMENTS[name]:
            text = self._text(source)
            digest.update(text.encode("utf-8"))
            images.update(re.findall(r"!\[[^\]]*\]\(([^)\s]+)", text))
        for image in sorted(images):
            file = self.pdf_file(name).parent / image
            digest.update(image.encode("utf-8"))
            digest.update(file.read_bytes() if file.is_file() else b"missing")
        for option in self.project.PANDOC.get(name, ()):
            digest.update(option.encode("utf-8"))
        return f"source-sha256: {digest.hexdigest()}"

    def pandoc(self, name: str) -> list[str]:
        """Build the arguments of pandoc for a document (run in the root).

        Args:
            name: Key of ``DOCUMENTS``.

        Returns:
            Sources, output, options of the project and the stamp.
        """
        pdf = self.pdf_file(name).relative_to(self.root)
        return [*self.project.DOCUMENTS[name], "-o", str(pdf), "--pdf-engine=xelatex",
                f"--resource-path={pdf.parent}", *self.project.PANDOC.get(name, ()),
                "-V", f"subject={self.stamp(name)}"]

    @staticmethod
    def pdf_subject(data: bytes) -> str | None:
        """Return the subject field of a PDF (plain or in a compressed object stream).

        Args:
            data: Content of the PDF file.

        Returns:
            The subject, or None when the file has none.
        """
        for stream in [b"", *re.findall(rb"stream\r?\n(.*?)endstream", data, re.DOTALL)]:
            try:
                text = zlib.decompress(stream) if stream else data
            except zlib.error:
                continue                                    # an image or a font, not compressed text
            found = re.search(rb"/Subject\s*(?:<([0-9A-Fa-f\s]*)>|\(((?:\\.|[^\\)])*)\))", text)
            if found and found.group(1) is None:
                return found.group(2).decode("latin-1")
            if found:
                raw = bytes.fromhex(found.group(1).decode())
                return raw.decode("utf-16" if raw.startswith(b"\xfe\xff") else "latin-1")
        return None

    def stale_pdfs(self) -> list[str]:
        """List the documents whose PDF does not carry the present stamp.

        Returns:
            Names of documents.
        """
        return [name for name in self.project.PDF if not self.pdf_file(name).is_file()
                or self.pdf_subject(self.pdf_file(name).read_bytes()) != self.stamp(name)]

    def pdf(self) -> list[str]:
        """Compare every PDF with its sources.

        Returns:
            One line per PDF that was built from other sources or is missing.
        """
        return [f"{self.pdf_file(name).relative_to(self.root)}: not built from the committed "
                f"{' + '.join(self.project.DOCUMENTS[name])} and their images - {BUILD_HINT}"
                for name in self.stale_pdfs()]

    # --- titles, links, change ---------------------------------------------------

    def titles(self) -> list[str]:
        """Look for a release number or a date in the title block of a living document.

        Returns:
            One line per finding.
        """
        out = []
        for name in self.project.LIVING:
            path = self.project.DOCUMENTS[name][0]
            block = self._text(path).split("\n---\n", 1)[0]
            for key in ("title", "subtitle", "date"):
                found = re.search(rf'^{key}: *"?(.*?)"?$', block, re.MULTILINE)
                if found and re.search(r"\d+\.\d+\.\d+|\d{4}-\d{2}-\d{2}", found.group(1)):
                    out.append(f"{path}: {key} '{found.group(1)}' names a release or a date - "
                               "it is outdated with the next release, remove it")
        return out

    def links(self) -> list[str]:
        """Check the relative links and anchors.

        Returns:
            One line per link that does not resolve.
        """
        return broken_links(self.root)

    def change(self) -> list[str]:
        """Check that every announced change since the last release is documented.

        Returns:
            One line per missing part; an unpacked archive without ``.git``
            has no changes to look at.
        """
        return DocsChange(self.root).problems() if (self.root / ".git").exists() else []

    # --- all ---------------------------------------------------------------------

    def problems(self, check: str) -> list[str]:
        """Run one check.

        Args:
            check: One of :attr:`CHECKS`.

        Returns:
            What is outdated or missing; empty when the documentation is current.
        """
        return list(getattr(self, check)())

    def main(self, argv: list[str]) -> int:
        """Run the command line.

        Args:
            argv: Arguments without the program name.

        Returns:
            Exit code: 0 current (or the action done), 1 something is outdated.
        """
        parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n", maxsplit=1)[0])
        parser.add_argument("action", nargs="?", default="check",
                            choices=("check", "generate", "stale", "record", "stale-pdf", "pandoc"))
        parser.add_argument("name", nargs="?", choices=tuple(self.project.DOCUMENTS))
        parser.add_argument("--all", action="store_true", help="every image or PDF, current ones too")
        args = parser.parse_args(argv)
        if args.action == "check":
            found = [line for check in self.CHECKS for line in self.problems(check)]
            print("\n".join(found) or "documentation is current")
            return 1 if found else 0
        lines: list[str] = []
        if args.action == "generate":
            for path, text in self.stale_generated().items():
                (self.root / path).parent.mkdir(parents=True, exist_ok=True)
                (self.root / path).write_text(text, encoding="utf-8")
                lines.append(path)
        elif args.action == "record":
            self.record_images()
        elif args.action == "stale":
            lines = list(self.image_sources()) if args.all else self.stale_images()
        elif args.action == "stale-pdf":
            lines = list(self.project.PDF) if args.all else self.stale_pdfs()
        elif args.name:
            lines = self.pandoc(args.name)
        else:
            parser.error("pandoc needs the name of a document")
        print("".join(f"{line}\n" for line in lines), end="")
        return 0


if __name__ == "__main__":
    sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools")]
    import docs_project
    sys.exit(DocsState(docs_project).main(sys.argv[1:]))
