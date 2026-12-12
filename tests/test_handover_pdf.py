"""The handover PDF belongs to the handover Markdown next to it (bundle v29, handover chapter 10).

docs/build-pdf.sh writes the SHA-256 of docs/dev-conventions-handover.md into the subject field of
docs/dev-conventions-handover.pdf. This test reads that field and compares it with the Markdown,
so a PDF built from an older text fails the gates and cannot be pushed.
"""
from __future__ import annotations

import hashlib
import re
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARKDOWN = ROOT / "docs" / "dev-conventions-handover.md"
PDF = ROOT / "docs" / "dev-conventions-handover.pdf"


def pdf_subject(data: bytes) -> str | None:
    """Return the subject field of a PDF (plain or in a compressed object stream).

    Args:
        data: Content of the PDF file.

    Returns:
        The subject, or None when the file has none.
    """
    chunks = [data]
    for stream in re.finditer(rb"stream\r?\n(.*?)endstream", data, re.DOTALL):
        try:
            chunks.append(zlib.decompress(stream.group(1)))
        except zlib.error:
            continue
    for chunk in chunks:
        found = re.search(rb"/Subject\s*(<[0-9A-Fa-f\s]*>|\((?:\\.|[^\\)])*\))", chunk)
        if not found:
            continue
        value = found.group(1)
        if value.startswith(b"<"):
            raw = bytes.fromhex(re.sub(rb"\s", b"", value[1:-1]).decode())
            return raw[2:].decode("utf-16-be") if raw.startswith(b"\xfe\xff") else raw.decode("latin-1")
        return value[1:-1].decode("latin-1")
    return None


def test_pdf_built_from_this_markdown() -> None:
    """The PDF exists and names the SHA-256 of the Markdown next to it."""
    assert PDF.is_file(), "docs/dev-conventions-handover.pdf is missing - run docs/build-pdf.sh"
    expected = hashlib.sha256(MARKDOWN.read_bytes()).hexdigest()
    assert pdf_subject(PDF.read_bytes()) == f"source-sha256: {expected}", \
        "the PDF was built from another Markdown - run docs/build-pdf.sh and commit both files"


def test_subject_reader() -> None:
    """The reader understands a plain string and a UTF-16 hex string."""
    assert pdf_subject(b"<< /Subject (source-sha256: ab) >>") == "source-sha256: ab"
    hexed = ("feff" + "source".encode("utf-16-be").hex()).encode()
    assert pdf_subject(b"<</Subject<" + hexed + b">>>") == "source"
    assert pdf_subject(b"%PDF-1.5 nothing") is None
