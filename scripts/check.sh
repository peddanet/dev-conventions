#!/usr/bin/env bash
# check.sh - quality gates of the dev-conventions repository itself.
#
# Not a bundle file for projects (they copy templates/check.sh). Since bundle
# v27 the bundle applies its own rules (handover chapter 5) to itself: the
# seven gates of templates/check.sh, adapted to the folders of this
# repository, the development venv, parallel tests and the check cache.
#
# Usage:  scripts/check.sh [--fast] [--only GATE] [--yes]     (run by .githooks/pre-push)
#
#   --fast       skip the gate "tests"
#   --only GATE  run one gate only
#   --yes        no question (TEST_WORKERS=ask becomes free)
#   -h, --help   this text
#
# Gates, in this order:
#   privacy   scripts/privacy_scan.py - files, paths, PDFs, commit messages and
#             identities against the local deny lists of all own tools and the
#             private sources of ~/.config/dev-conventions/privacy/sources.txt
#   shell     shellcheck (as bash) over every shell script of the repository;
#             the templates are fragments without a shebang
#   format    pycodestyle, max line 120, over scripts/, templates/, tests/
#   lint      pylint 10.00/10 (Google docstrings, max line 120; pyproject.toml)
#   types     mypy over scripts/, templates/, tests/
#   security  bandit over scripts/ and templates/ (the tests start git and the
#             scripts on purpose; exceptions per line with "# nosec <id> - reason")
#   tests     pytest over tests/ on TEST_WORKERS workers (pytest-xdist,
#             --dist load: the slow release tests are single functions, so
#             each test may go to any worker); no coverage threshold - most of
#             the code under test is shell, run in subprocesses
#
# TEST_WORKERS: free (default: threads minus the load of the last minute),
# all, a number (1 = one after another) or ask; from the environment, else
# from ~/.config/dev-conventions/release.conf (tools/answers.sh), else free.
#
# Check cache (bundle v23 rule): a gate that passed for exactly this content
# (tree of the working copy, Python, installed packages) is skipped, so the
# pre-push hook after a green run repeats only privacy and shell. Stored in
# .git/checked-gates; CHECK_FULL=1 runs every gate; CI and --only never cache.
#
# The tools come from the extra "dev" in pyproject.toml, installed once per
# clone into .venv (normal user):
#     python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'
# The script activates .venv itself; shellcheck and pdftotext come from apt
# (sudo apt install shellcheck poppler-utils - sudo because apt writes to /usr).
# Exit code: 0 all passed, 1 a gate failed, 2 wrong usage or missing file.
# Runs as a normal user; writes only .git/checked-gates and the OCR cache of
# the privacy scan.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
[[ -f tools/output.sh ]] || { echo "check.sh: tools/output.sh is missing" >&2; exit 2; }
# shellcheck source=tools/output.sh
source tools/output.sh
# shellcheck source=tools/answers.sh
source tools/answers.sh
export PYTHONDONTWRITEBYTECODE=1

if [[ -z "${VIRTUAL_ENV:-}" && -f .venv/bin/activate ]]; then
    # shellcheck disable=SC1091  # created per clone, not part of the repository
    source .venv/bin/activate
    detail "venv: .venv (activated for this check)"
fi

GATES=(privacy shell format lint types security tests)
PYDIRS=(scripts templates tests)
declare -A ABOUT=(
    [privacy]="scripts/privacy_scan.py · files, paths, history"
    [shell]="shellcheck"
    [format]="pycodestyle · max line 120"
    [lint]="pylint · 10.00/10, max line 120"
    [types]="mypy"
    [security]="bandit"
    [tests]="pytest · xdist --dist load"
)
declare -A NEEDS=(
    [shell]=shellcheck [format]=pycodestyle [lint]=pylint [types]=mypy [security]=bandit
)

FAST=false
ONLY=""
YES=false
XDIST=()
WORKERS=1
while (($#)); do
    case "$1" in
        --fast) FAST=true ;;
        --only) ONLY="${2:-}"; shift ;;
        --yes|-y) YES=true ;;
        -h|--help) sed -n '2,/^set -euo/p' "$0" | sed '$d; s/^# \{0,1\}//'; exit 0 ;;
        *) echo "check.sh: unknown argument $1" >&2; exit 2 ;;
    esac
    shift
done
if [[ -n "$ONLY" && -z "${ABOUT[$ONLY]:-}" ]]; then
    echo "check.sh: unknown gate '$ONLY' - one of: ${GATES[*]}" >&2
    exit 2
fi

# --- the gates: each prints its own output; its last line is the fact -------------
shell_scripts() {
    local files=()
    mapfile -t files < <(git ls-files '*.sh' .githooks/pre-push)
    ((${#files[@]})) || { echo "no shell scripts found"; return 1; }
    shellcheck -x -s bash "${files[@]}"
    echo "${#files[@]} script(s), no finding"
}
# workers - number of pytest workers (sets WORKERS; 1 = one after another)
workers() {
    local threads load free want from answer="" begin
    threads="$(nproc)"
    load="$(cut -d ' ' -f 1 /proc/loadavg)"
    free="$(awk -v t="$threads" -v l="$load" 'BEGIN { f = t - int(l + 0.5); print (f < 1 ? 1 : f) }')"
    want=free from=default
    if [[ -n "${TEST_WORKERS:-}" ]]; then
        want="$TEST_WORKERS" from="TEST_WORKERS"
    elif [[ -n "${CHECK_WORKERS:-}" ]]; then
        want="$CHECK_WORKERS" from="CHECK_WORKERS"
    elif [[ -n "${CI:-}" ]]; then
        want=all from="CI"
    else
        answers_load || exit 2
        want="${ANSWER[TEST_WORKERS]}" from="${ANSWER_FROM[TEST_WORKERS]}"
    fi
    if [[ "$want" == ask ]]; then
        if ! $YES && [[ -t 0 && -t 1 ]] && ((free > 1)); then
            begin=$SECONDS
            attention "$free of $threads threads free - run the tests on $free workers?"
            read -r -p "  $free of $threads threads free (load $load) - run the tests on $free workers? [Y/n] " answer \
                || answer=n
            detail "waited $((SECONDS - begin)) s for the answer (not counted as gate time)"
            if [[ "$answer" =~ ^[nN]$ ]]; then want=1; else want=free; fi
        else
            want=free
        fi
    fi
    case "$want" in
        free) WORKERS=$free ;;
        all) WORKERS=$threads ;;
        *) [[ "$want" =~ ^[0-9]+$ ]] || { note "test workers '$want' ($from) is no number - one worker"; want=1; }
           WORKERS=$((want > 1 ? want : 1)) ;;
    esac
    detail "tests: $WORKERS worker(s) - TEST_WORKERS=$want ($from); $free of $threads threads free (load $load)"
    if ((WORKERS > 1)) && ! python3 -c 'import xdist' 2>/dev/null; then
        note "pytest-xdist is not installed - the tests run one after another (.venv/bin/pip install -e '.[dev]')"
        WORKERS=1
    fi
}
run_gate() {
    case "$1" in
        privacy)  python3 scripts/privacy_scan.py ;;
        shell)    shell_scripts ;;
        format)   pycodestyle --max-line-length=120 "${PYDIRS[@]}" && echo "no finding" ;;
        lint)     pylint "${PYDIRS[@]}" ;;
        types)    mypy "${PYDIRS[@]}" ;;
        security) bandit -q -r scripts templates && echo "no finding" ;;
        tests)    python3 -m pytest -q -p no:cacheprovider "${XDIST[@]}" tests ;;
    esac
}

# --- check cache: every gate once per tree (bundle v23) ---------------------------
GITDIR="$(git rev-parse --git-dir 2>/dev/null || echo .git)"
CHECKED_GATES="$GITDIR/checked-gates"
check_key() {
    local idx tree
    idx="$(mktemp)"
    cp "$GITDIR/index" "$idx" 2>/dev/null || true
    tree="$(GIT_INDEX_FILE="$idx" git add -A >/dev/null 2>&1 \
            && GIT_INDEX_FILE="$idx" git write-tree)" || tree=""
    rm -f "$idx"
    [[ -n "$tree" ]] || return 1
    printf '%s py%s deps-%s\n' "$tree" \
        "$(python3 -c 'import sys; print("%d.%d.%d" % sys.version_info[:3])')" \
        "$(python3 -m pip list --format=freeze 2>/dev/null | sha256sum | cut -c1-12)"
}
gate_passed() {
    [[ -n "$KEY" && -f "$CHECKED_GATES" ]] && grep -qxF "$KEY $1" "$CHECKED_GATES"
}
gate_remember() {
    [[ -n "$KEY" ]] || return 0
    { [[ -f "$CHECKED_GATES" ]] && tail -n 499 "$CHECKED_GATES"; echo "$KEY $1"; } >"$CHECKED_GATES.tmp"
    mv "$CHECKED_GATES.tmp" "$CHECKED_GATES"
}
KEY=""
if [[ -z "$ONLY" && "${CI:-}" != "true" && "${CHECK_FULL:-0}" != "1" ]]; then
    KEY="$(check_key)" || KEY=""
fi

# --- run ---------------------------------------------------------------------------
START=$SECONDS
LOG="$(mktemp)"
trap 'rm -f "$LOG"' EXIT
selected=("${GATES[@]}")
[[ -z "$ONLY" ]] || selected=("$ONLY")
title "Gates of the dev-conventions repository"
n=0 failed="" passed=0 skipped=0 reused=0
for gate in "${selected[@]}"; do
    n=$((n + 1))
    stage "[$n/${#selected[@]}] $gate" "${ABOUT[$gate]}"
    if $FAST && [[ "$gate" == tests ]]; then
        skip "tests" "--fast"
        skipped=$((skipped + 1))
        continue
    fi
    if [[ "$gate" != privacy && "$gate" != shell ]] && gate_passed "$gate"; then
        skip "$gate" "passed before for this tree"
        skipped=$((skipped + 1)) reused=$((reused + 1))
        continue
    fi
    tool="${NEEDS[$gate]:-}"
    if [[ -n "$tool" ]] && ! command -v "$tool" >/dev/null; then
        fail "$gate" "$tool is missing"
        detail "create the venv once: python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'"
        [[ "$tool" != shellcheck ]] || detail "shellcheck: sudo apt install shellcheck (apt writes to /usr)"
        failed="$gate"
        break
    fi
    if [[ "$gate" == tests ]]; then
        workers
        XDIST=()
        ((WORKERS == 1)) || XDIST=(-n "$WORKERS" --dist load)
    fi
    begin=$SECONDS code=0
    if [[ "$gate" == tests ]]; then
        run_gate "$gate" 2>&1 | tee "$LOG" || code=${PIPESTATUS[0]}
    else
        run_gate "$gate" >"$LOG" 2>&1 || code=$?
    fi
    fact="$(grep -v '^[[:space:]]*$' "$LOG" | tail -n 1 | cut -c 1-44)"
    if ((code == 0)); then
        pass "${fact:-$gate}" "$((SECONDS - begin)) s"
        passed=$((passed + 1))
        [[ "$gate" == privacy || "$gate" == shell ]] || gate_remember "$gate"
    else
        fail "$gate" "$((SECONDS - begin)) s"
        [[ "$gate" == tests ]] || tail -n 30 "$LOG" | while IFS= read -r line; do detail "$line"; done
        failed="$gate"
        break
    fi
done

title "Result"
((reused == 0)) || note "$reused gate(s) passed before for this tree (${KEY%% *}); CHECK_FULL=1 runs them again"
if [[ -z "$failed" ]]; then
    info "${G}${B}DONE${X}  $passed passed, $skipped skipped  $(ts "$((SECONDS - START)) s")"
    exit 0
fi
info "${R}${B}FAILED${X}  gate $failed - nothing may leave the machine  $(ts "$((SECONDS - START)) s")"
exit 1
