#!/usr/bin/env bash
# build_docs.sh - bring the generated and built documentation up to date (dev-conventions bundle).
#
# Usage:  tools/build_docs.sh [--all] [--check]
#
#   --all        render every diagram and build every PDF again
#   --check      change nothing: list what is outdated (exit code 1)
#   -h, --help   this text
#
# Copied byte for byte to tools/build_docs.sh; what the project has stands in
# tools/docs_project.py. Steps:
#   1  write the generated files that differ (docs_project.generated())
#   2  render every diagram source (.mmd, .svg) that changed since its PNG
#      was rendered; sources.sha256 next to them records the sources
#   3  build every PDF whose Markdown, images or options changed; the SHA-256
#      of its sources goes into the subject field of the PDF
#   4  tools/docs_state.py lists what is still outdated or missing
#
# What is current is not touched, so a second run changes no file. The gate
# "tests" (tests/test_docs_current.py) fails while something is outdated.
#
# Needs python3 with the package installed (the development venv) and, only
# when there is something to build, pandoc, xelatex, mmdc and rsvg-convert:
#   sudo apt install pandoc texlive-xetex texlive-latex-extra fonts-dejavu librsvg2-bin
#   sudo npm install -g @mermaid-js/mermaid-cli
# (sudo because apt and a global npm installation write to system folders).
# BUILD_DOCS_MMDC_ARGS holds further arguments for mmdc, e.g. "-p FILE" with
# a puppeteer configuration.
# Runs as a normal user; writes only the documentation of the project.
# Exit code: 0 everything current, 1 something is still outdated, 2 wrong
# usage or missing tool.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if [[ ! -f tools/output.sh ]]; then
    echo "build_docs.sh: tools/output.sh is missing - copy tools/output.sh of the dev-conventions bundle" >&2
    exit 2
fi
# shellcheck source=tools/output.sh disable=SC1091  # path chosen at run time
source tools/output.sh

ALL=()
CHECK=false
while (($#)); do
    case "$1" in
        --all) ALL=(--all) ;;
        --check) CHECK=true ;;
        -h|--help) sed -n '2,/^set -euo/p' "$0" | sed '$d; s/^# \{0,1\}//'; exit 0 ;;
        *) echo "build_docs.sh: unknown argument $1" >&2; exit 2 ;;
    esac
    shift
done

if [[ -z "${VIRTUAL_ENV:-}" && -f .venv/bin/activate ]]; then
    # shellcheck disable=SC1091  # path chosen at run time
    source .venv/bin/activate
    detail "venv: .venv (activated for this build)"
fi
export PYTHONDONTWRITEBYTECODE=1

# state ACTION ... - run docs_state.py; its lines go to the array LINES
state() {
    local out
    out="$(python3 tools/docs_state.py "$@")" || { echo "build_docs.sh: docs_state.py $1 failed" >&2; exit 2; }
    LINES=()
    [[ -z "$out" ]] || mapfile -t LINES <<<"$out"
}
need() {
    command -v "$1" >/dev/null && return
    echo "build_docs.sh: missing $1 - see the header of this script for the apt and npm lines" >&2
    exit 2
}

if $CHECK; then
    title "Documentation · check"
    python3 tools/docs_state.py check || exit 1
    exit 0
fi

read -r -a MMDC_ARGS <<<"${BUILD_DOCS_MMDC_ARGS:-}"
STARTED=$SECONDS
title "Documentation · build"

began=$SECONDS
stage "[1/4] generate" "docs_project.generated()"
state generate
for file in "${LINES[@]}"; do detail "written: $file"; done
if ((${#LINES[@]})); then pass "${#LINES[@]} file(s) written" "$((SECONDS - began)) s"; else skip "generate" "all current"; fi

began=$SECONDS
stage "[2/4] images" "mmdc, rsvg-convert"
state stale "${ALL[@]}"
sources=("${LINES[@]}")
count=0
for source in "${sources[@]}"; do
    count=$((count + 1))
    info "image $count/${#sources[@]}  $source"
    case "$source" in
        *.mmd) need mmdc; mmdc -q "${MMDC_ARGS[@]}" -i "$source" -o "${source%.mmd}.png" -s 2 -b white ;;
        *.svg) need rsvg-convert; rsvg-convert -z 2 "$source" -o "${source%.svg}.png" ;;
    esac
done
state record
if ((count)); then pass "$count image(s) rendered" "$((SECONDS - began)) s"; else skip "images" "all current"; fi

built=$SECONDS
stage "[3/4] pdf" "pandoc, xelatex"
state stale-pdf "${ALL[@]}"
documents=("${LINES[@]}")
count=0
for name in "${documents[@]}"; do
    count=$((count + 1))
    began=$SECONDS
    info "document $count/${#documents[@]}  $name"
    need pandoc
    need xelatex
    state pandoc "$name"
    pandoc "${LINES[@]}"
    detail "done: $name, $((SECONDS - began)) s"
done
if ((count)); then pass "$count PDF(s) built" "$((SECONDS - built)) s"; else skip "pdf" "all current"; fi

stage "[4/4] check" "tools/docs_state.py"
code=0
python3 tools/docs_state.py check || code=1

title "Result"
if ((code)); then
    printf '  %sFAILED%s  the lines above name what is still missing - correct it, then run this script again\n' "$R$B" "$X"
    exit 1
fi
printf '  %sDONE%s  documentation is current, %s s - commit the changed files\n' "$G$B" "$X" "$((SECONDS - STARTED))"
