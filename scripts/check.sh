#!/usr/bin/env bash
# check.sh - quality gates of the dev-conventions repository itself.
#
# Not a bundle file for projects (they copy templates/check.sh). The bundle
# is public, so a push must not carry a private term; the gates are:
#
#   privacy  scripts/privacy_scan.py - files, paths, PDFs, commit messages and
#            identities against the local deny lists of all own tools
#   shell    shellcheck (as bash) over every shell script of the repository;
#            the templates are fragments without a shebang
#   tests    pytest over tests/
#
# Usage:  scripts/check.sh            (run by .githooks/pre-push)
#
# Needs python3, pytest, shellcheck and pdftotext (poppler-utils).
# Runs as a normal user; writes nothing but caches of pytest and the scan.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
[[ -f tools/output.sh ]] || { echo "check.sh: tools/output.sh is missing" >&2; exit 2; }
# shellcheck source=tools/output.sh
source tools/output.sh

title "Gates of the dev-conventions repository"
failed=0
n=0
run_gate() {
    local name="$1" tool="$2" started log rc
    shift 2
    n=$((n + 1))
    stage "[$n/3] $name" "$tool"
    started=$SECONDS
    log="$(mktemp)"
    if "$@" >"$log" 2>&1; then rc=0; else rc=$?; fi
    if (( rc == 0 )); then
        pass "$(tail -n 1 "$log")" "$((SECONDS - started)) s"
    else
        fail "exit code $rc" "$((SECONDS - started)) s"
        while IFS= read -r line; do detail "$line"; done < <(tail -n 25 "$log")
        failed=1
    fi
    rm -f "$log"
}

mapfile -t shells < <(git ls-files '*.sh' .githooks/pre-push)
run_gate privacy "scripts/privacy_scan.py" python3 scripts/privacy_scan.py
# shellcheck disable=SC2016  # $@ and $# belong to the inner bash, not to this script
run_gate shell "shellcheck" bash -c 'shellcheck -x -s bash "$@" && echo "${#} script(s), no finding"' _ "${shells[@]}"
run_gate tests "pytest" env PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider tests

if (( failed )); then
    title "Result  ${R}FAILED${C}  nothing may leave the machine"
    exit 1
fi
title "Result  ${G}DONE${C}  all gates passed"
