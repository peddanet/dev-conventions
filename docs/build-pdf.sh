#!/usr/bin/env bash
# build-pdf.sh - build the PDF of the handover from its Markdown (dev-conventions bundle).
#
# Usage:  docs/build-pdf.sh [docs/dev-conventions-handover_vN_<date>.md]
#         (default: the newest handover in docs/)
#
# Writes the PDF next to the Markdown, same name with .pdf. Clickable table
# of contents, page numbers, the abstract of the front matter, code blocks on
# grey without line wrapping and, up to 48 lines, on one page
# (docs/pdf/codeblocks.lua, docs/pdf/header.tex).
# Needs pandoc and xelatex (Ubuntu: sudo apt install pandoc texlive-xetex
# texlive-latex-extra fonts-dejavu - sudo because apt writes to /usr).
# Runs as a normal user; writes only the PDF.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
SOURCE="${1:-$(find docs -maxdepth 1 -name 'dev-conventions-handover_v*.md' | sort -V | tail -n 1)}"
[[ -f "$SOURCE" ]] || { echo "build-pdf.sh: no handover Markdown found" >&2; exit 2; }
for tool in pandoc xelatex; do
    command -v "$tool" >/dev/null || { echo "build-pdf.sh: missing $tool" >&2; exit 2; }
done
pandoc "$SOURCE" -o "${SOURCE%.md}.pdf" \
    --pdf-engine=xelatex --toc --toc-depth=2 --number-sections \
    --lua-filter=docs/pdf/codeblocks.lua --include-in-header=docs/pdf/header.tex \
    -V geometry:a4paper,margin=2cm -V mainfont="DejaVu Serif" -V monofont="DejaVu Sans Mono" \
    -V fontsize=10pt -V colorlinks=true -V linkcolor=blue -V urlcolor=blue -V toccolor=black
echo "${SOURCE%.md}.pdf"
