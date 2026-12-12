#!/usr/bin/env bash
# build-pdf.sh - build the PDF of the handover from its Markdown (dev-conventions bundle).
#
# Usage:  docs/build-pdf.sh
#
# Reads docs/dev-conventions-handover.md and writes docs/dev-conventions-handover.pdf
# next to it. Both files carry no version in their names (bundle v29): the
# version stands in the document and in the git tag, and both are committed
# together. The SHA-256 of the Markdown goes into the subject field of the
# PDF ("source-sha256: <hash>"); tests/test_handover_pdf.py fails while the
# PDF was built from another Markdown, so an outdated PDF cannot be pushed.
# Clickable table of contents, page numbers, the abstract of the front
# matter, code blocks on grey without line wrapping and, up to 48 lines, on
# one page (docs/pdf/codeblocks.lua, docs/pdf/header.tex).
# Needs pandoc and xelatex (Ubuntu: sudo apt install pandoc texlive-xetex
# texlive-latex-extra fonts-dejavu - sudo because apt writes to /usr).
# Runs as a normal user; writes only the PDF.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
SOURCE="docs/dev-conventions-handover.md"
[[ -f "$SOURCE" ]] || { echo "build-pdf.sh: $SOURCE is missing" >&2; exit 2; }
for tool in pandoc xelatex sha256sum; do
    command -v "$tool" >/dev/null || { echo "build-pdf.sh: missing $tool" >&2; exit 2; }
done
HASH="$(sha256sum "$SOURCE" | cut -d ' ' -f 1)"
pandoc "$SOURCE" -o "${SOURCE%.md}.pdf" \
    --pdf-engine=xelatex --toc --toc-depth=2 --number-sections \
    --lua-filter=docs/pdf/codeblocks.lua --include-in-header=docs/pdf/header.tex \
    -V geometry:a4paper,margin=2cm -V mainfont="DejaVu Serif" -V monofont="DejaVu Sans Mono" \
    -V fontsize=10pt -V colorlinks=true -V linkcolor=blue -V urlcolor=blue -V toccolor=black \
    -V subject="source-sha256: $HASH"
echo "${SOURCE%.md}.pdf (source-sha256: $HASH)"
