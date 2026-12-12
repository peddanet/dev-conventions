#!/usr/bin/env bash
# install.sh - install a release of this tool for the current user, with or without a clone.
#
# Made from templates/install.sh of the dev-conventions bundle (since v28). Edit only the project
# block below; everything after its end marker is identical to the bundle (tools/bundle.sha256
# names the hash of that part). "./install.sh --help" explains the use.
# --- project block (edit) ---
TOOL="example-tool"                  # command name, data folder, link
PYTHON_MIN="3.12"                    # oldest Python the tool supports
DEFAULT_REPO_URL=""                  # public repository, or empty: then install.conf names it
ALLOWED_SIGNERS=""                   # "<principal> ssh-ed25519 AAAA..." per line, or empty
PACKAGE_INDEX=""                     # default Python package index, or empty: PyPI
SYSTEM_PACKAGES=""                   # more "command=apt-package" pairs, e.g. "ffmpeg=ffmpeg"
POST_INSTALL=""                      # tool arguments run after the install, ";" between runs
# --- end of project block (do not edit below) ---
set -euo pipefail

usage() {
    cat <<EOF
Usage: install.sh [vX.Y.Z] [--from URL|PATH]     install the newest or the given release
       install.sh --list   [--from URL|PATH]     list the release tags
       install.sh --latest [--from URL|PATH]     print the newest release tag (for "$TOOL update")
       install.sh --help

Installs the release tag vX.Y.Z of $TOOL - never a working tree - for the current user:
  ${XDG_DATA_HOME:-~/.local/share}/$TOOL/venv          the installed release
  ~/.local/bin/$TOOL                         link to venv/bin/$TOOL
  ${XDG_DATA_HOME:-~/.local/share}/$TOOL/install.sh    copy of this installer (updates without a clone)
  ${XDG_DATA_HOME:-~/.local/share}/$TOOL/install.state source, tag, commit, signature, date

Where the release comes from (the first that applies, always reported):
  1. --from URL|PATH                 a repository named on the command line
  2. a clone                         this file lies in a clone of $TOOL: its remote "origin"
  3. install.conf                    REPO_URL lines of ${XDG_CONFIG_HOME:-~/.config}/$TOOL/install.conf,
                                     tried in their order (e.g. GitHub, then a Forgejo mirror)
  4. the project default             DEFAULT_REPO_URL of this file
  5. the last install                the source noted in install.state
A source that does not answer is skipped with a note; the next one is tried.

install.conf (read, never run; one KEY=VALUE per line, # comments):
  REPO_URL=URL               repository; repeat the line for more sources, best first
  PACKAGE_INDEX=URL          Python package index used first (e.g. an own mirror)
  ALLOW_PUBLIC_INDEX=yes|no  fall back to PyPI when PACKAGE_INDEX fails (default no)

Authenticity: when the project names ALLOWED_SIGNERS, every tag must carry a valid SSH
signature of one of them (git verify-tag); otherwise the install stops with exit code 4.

Runs as a normal user, never calls sudo, writes only below the data folder, ~/.local/bin and a
temporary folder. Missing system packages are listed with the full "sudo apt install" command.
Exit codes: 0 installed, 1 failed, 2 wrong use or configuration, 3 system package missing,
4 authenticity not proven.
PIP_INSTALL_CMD replaces the pip step (tests): called with VENV and the source folder.
EOF
}

# -- console output: the look of tools/output.sh (a single downloaded file cannot source it) -------
if [[ -n "${NO_COLOR:-}" ]]; then
    COLOR=0
elif [[ -n "${FORCE_COLOR:-}" || -t 1 ]]; then
    COLOR=1
else
    COLOR=0
fi
if (( COLOR )); then
    B=$'\e[1m' D=$'\e[2m' R=$'\e[31m' G=$'\e[32m' Y=$'\e[33m'
    BL=$'\e[34m' C=$'\e[36m' X=$'\e[0m'
else
    B="" D="" R="" G="" Y="" BL="" C="" X=""
fi
visible() {  # the text without colour codes
    printf '%s' "$1" | sed 's/\x1b\[[0-9;]*m//g'
}
pad() {     # text padded with spaces to a width in characters
    local LC_ALL=C.UTF-8 plain   # count characters, not bytes ("·", "≥", "…")
    plain="$(visible "$1")"
    printf '%s%*s' "$1" $(($2 > ${#plain} ? $2 - ${#plain} : 0)) ""
}
title() {   # level 1: one block of the whole run
    local LC_ALL=C.UTF-8 plain
    plain="$(visible "$1")"
    printf '\n%s%s══ %s %s%s\n' "$B" "$C" "$1" \
        "$(printf '═%.0s' $(seq 1 $((68 - ${#plain}))))" "$X"
}
stage() {   # level 2: one gate / one CI job / one step
    printf '\n%s%s▶ %s%s %s%s%s\n' "$B" "$BL" "$1" "$X" "$D" "${2:-}" "$X"
}
info() { printf '  %s\n' "$1"; }
detail() { printf '  %s%s%s\n' "$D" "$1" "$X"; }
pass() { printf '  %s✔ PASS%s  %s %s%s%s\n' "$G$B" "$X" "$(pad "$1" 44)" "$D" "$2" "$X"; }
fail() { printf '  %s✘ FAIL%s  %s %s%s%s\n' "$R$B" "$X" "$(pad "$1" 44)" "$D" "$2" "$X"; }
skip() { printf '  %s– SKIP%s  %s %s%s%s\n' "$Y$B" "$X" "$(pad "$1" 44)" "$D" "$2" "$X"; }
note() { printf '  %s! %s%s\n' "$Y" "$1" "$X"; }

# -- helpers ----------------------------------------------------------------------------------------
QUIET=0                    # --list / --latest: only the data on standard output
STEP_START=$SECONDS
die() {     # die CODE MESSAGE...: result line, the cause, exit code
    local code=$1
    shift
    if (( QUIET )); then
        printf 'install.sh: %s\n' "$*" >&2
    else
        fail "${STEP:-install}" "$(( SECONDS - STEP_START )) s" >&2
        printf '%s✘ install.sh:%s %s\n' "$R" "$X" "$*" >&2
        title "FAILED" >&2
        info "nothing changed after the failing step; run ./install.sh again after the fix" >&2
    fi
    exit "$code"
}
say() { (( QUIET )) || "$@"; }
begin() {   # begin "n/6 name" "detail": a new stage
    STEP="${1#* }"
    STEP_START=$SECONDS
    say stage "[$1]" "${2:-}"
}
done_step() { say pass "$STEP" "${1:-$(( SECONDS - STEP_START )) s}"; }
in_path() { case ":$PATH:" in *":$1:"*) return 0 ;; *) return 1 ;; esac; }
abs_dir() { # an XDG variable or its default: unset, empty and relative values mean the default
    case "${1:-}" in /*) printf '%s' "$1" ;; *) printf '%s' "$2" ;; esac
}
version_ge() {  # version_ge A B: true if A >= B (dotted numbers)
    [[ "$(printf '%s\n%s\n' "$1" "$2" | sort -V | head -n 1)" == "$2" ]]
}

# -- command line -----------------------------------------------------------------------------------
MODE=install
FROM=""
TAG=""
while (( $# )); do
    case "$1" in
        -h|--help) usage; exit 0 ;;
        --list)    MODE=list; QUIET=1 ;;
        --latest)  MODE=latest; QUIET=1 ;;
        --from)    [[ $# -ge 2 ]] || die 2 "--from needs a URL or path"; FROM="$2"; shift ;;
        --version) [[ $# -ge 2 ]] || die 2 "--version needs a tag vX.Y.Z"; TAG="$2"; shift ;;
        v[0-9]*)   TAG="$1" ;;
        *)         die 2 "unknown argument: $1 (see --help)" ;;
    esac
    shift
done
[[ -z "$TAG" || "$TAG" =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ ]] || die 2 "not a release tag vX.Y.Z: $TAG"

SELF="$(readlink -f "${BASH_SOURCE[0]}")"
DATA_DIR="$(abs_dir "${XDG_DATA_HOME:-}" "$HOME/.local/share")/$TOOL"
CONF="$(abs_dir "${XDG_CONFIG_HOME:-}" "$HOME/.config")/$TOOL/install.conf"
VENV="$DATA_DIR/venv"
STATE="$DATA_DIR/install.state"
COPY="$DATA_DIR/install.sh"
BIN_DIR="${BIN_DIR:-$HOME/.local/bin}"
LINK="$BIN_DIR/$TOOL"
export GIT_TERMINAL_PROMPT=0       # stored credentials only: a source that wants a password is skipped

say title "$TOOL install"
# -- 1 check: install.conf and the system ---------------------------------------------------------
begin "1/6 check" "install.conf, system packages, Python"
CONF_URLS=()
ALLOW_PUBLIC_INDEX=no
if [[ -f "$CONF" ]]; then
    n=0
    while IFS= read -r line || [[ -n "$line" ]]; do
        n=$((n + 1))
        [[ "$line" =~ ^[[:space:]]*(#|$) ]] && continue
        [[ "$line" =~ ^([A-Z_]+)=(.*)$ ]] || die 2 "$CONF:$n: not KEY=VALUE: $line"
        key="${BASH_REMATCH[1]}"
        value="${BASH_REMATCH[2]}"
        case "$key" in
            REPO_URL)           CONF_URLS+=("$value") ;;
            PACKAGE_INDEX)      PACKAGE_INDEX="$value" ;;
            ALLOW_PUBLIC_INDEX) [[ "$value" =~ ^(yes|no)$ ]] \
                                    || die 2 "$CONF:$n: ALLOW_PUBLIC_INDEX must be yes or no"
                                ALLOW_PUBLIC_INDEX="$value" ;;
            *)                  die 2 "$CONF:$n: unknown key $key (REPO_URL, PACKAGE_INDEX, ALLOW_PUBLIC_INDEX)" ;;
        esac
    done < "$CONF"
    say detail "read $CONF"
fi
needed="git=git $SYSTEM_PACKAGES"
[[ -n "$ALLOWED_SIGNERS" ]] && needed+=" ssh-keygen=openssh-client"
missing=()
for pair in $needed; do
    command -v "${pair%%=*}" >/dev/null 2>&1 || missing+=("${pair#*=}")
done
if command -v python3 >/dev/null 2>&1; then
    python3 -c 'import venv, ensurepip' 2>/dev/null || missing+=("python3-venv")
else
    missing+=("python3" "python3-venv")
fi
if (( ${#missing[@]} )); then
    if (( ! QUIET )); then
        note "missing system packages: ${missing[*]}"
        info "install them once (sudo: apt writes to /usr; this script itself never uses sudo):"
        info "  sudo apt install ${missing[*]}"
        info "then run ./install.sh again"
    fi
    die 3 "system packages missing: ${missing[*]}"
fi
pyver="$(python3 -c 'import sys; print("%d.%d" % sys.version_info[:2])')"
version_ge "$pyver" "$PYTHON_MIN" || die 1 "Python >= $PYTHON_MIN required, found $pyver"
done_step "Python $pyver"

# -- 2 source: the first repository that answers --------------------------------------------------
begin "2/6 source" "--from, clone, install.conf, default, last install"
SOURCES=()       # "kind<TAB>url"
if [[ -n "$FROM" ]]; then
    SOURCES+=("--from"$'\t'"$FROM")
else
    toplevel="$(git -C "$(dirname "$SELF")" rev-parse --show-toplevel 2>/dev/null || true)"
    if [[ -n "$toplevel" && -f "$toplevel/pyproject.toml" ]] \
            && grep -qE "^name *= *\"$TOOL\"" "$toplevel/pyproject.toml"; then
        origin="$(git -C "$toplevel" remote get-url origin 2>/dev/null || true)"
        [[ -n "$origin" ]] || die 2 "clone $toplevel has no remote \"origin\": only pushed tags are installed"
        SOURCES+=("clone origin"$'\t'"$origin")
    fi
    for url in "${CONF_URLS[@]}"; do SOURCES+=("install.conf"$'\t'"$url"); done
    [[ -n "$DEFAULT_REPO_URL" ]] && SOURCES+=("project default"$'\t'"$DEFAULT_REPO_URL")
    if [[ -f "$STATE" ]]; then
        last="$(sed -n 's/^url=//p' "$STATE" | head -n 1)"
        [[ -n "$last" ]] && SOURCES+=("last install"$'\t'"$last")
    fi
fi
(( ${#SOURCES[@]} )) || die 2 "no source known: name one with --from, or write REPO_URL=... into $CONF"
KIND=""
URL=""
REFS=""
for entry in "${SOURCES[@]}"; do
    if refs="$(git ls-remote --tags "${entry#*$'\t'}" 'v*' 2>/dev/null)"; then
        KIND="${entry%%$'\t'*}"
        URL="${entry#*$'\t'}"
        REFS="$refs"
        break
    fi
    say note "no answer from ${entry%%$'\t'*}: ${entry#*$'\t'} - trying the next source"
done
[[ -n "$URL" ]] || die 1 "none of the ${#SOURCES[@]} source(s) answered"
TAGS="$(sed -n 's#.*refs/tags/\(v[0-9]*\.[0-9]*\.[0-9]*\)$#\1#p' <<<"$REFS" | sort -V)"
[[ -n "$TAGS" ]] || die 1 "no release tag vX.Y.Z at $URL"
case "$MODE" in
    list)   printf '%s\n' "$TAGS"; exit 0 ;;
    latest) tail -n 1 <<<"$TAGS"; exit 0 ;;
esac
[[ -n "$TAG" ]] || TAG="$(tail -n 1 <<<"$TAGS")"
grep -qxF -- "$TAG" <<<"$TAGS" || die 1 "unknown release $TAG at $URL (see ./install.sh --list)"
COMMIT="$(awk -v r="refs/tags/$TAG^{}" '$2 == r { print $1 }' <<<"$REFS")"
[[ -n "$COMMIT" ]] || COMMIT="$(awk -v r="refs/tags/$TAG" '$2 == r { print $1 }' <<<"$REFS")"
say info "$KIND: $URL"
done_step "$TAG"

# -- 3 fetch: exactly this tag into a temporary folder -------------------------------------------
begin "3/6 fetch" "git clone --depth 1 --branch $TAG"
WORK="$(mktemp -d)"
trap 'rm -rf -- "$WORK"' EXIT
SRC="$WORK/src"
git -c advice.detachedHead=false clone --quiet --depth 1 --branch "$TAG" -- "$URL" "$SRC" \
    || die 1 "cannot fetch $TAG from $URL"
got="$(git -C "$SRC" rev-parse HEAD)"
[[ "$got" == "$COMMIT" ]] || die 1 "fetched commit $got, but $URL names $COMMIT for $TAG"
done_step "${COMMIT:0:12}"

# -- 4 authenticity: SSH signature of the tag -----------------------------------------------------
begin "4/6 authenticity" "git verify-tag against ALLOWED_SIGNERS"
if [[ -n "$ALLOWED_SIGNERS" ]]; then
    printf '%s\n' "$ALLOWED_SIGNERS" > "$WORK/allowed_signers"
    if ! signer="$(git -C "$SRC" -c gpg.ssh.allowedSignersFile="$WORK/allowed_signers" \
            verify-tag "$TAG" 2>&1)"; then
        say detail "$signer"
        die 4 "$TAG carries no valid signature of an allowed signer - not installed"
    fi
    SIGNATURE="verified"
    done_step "signature valid"
else
    SIGNATURE="not checked"
    say note "the project names no signer: authenticity is not checked (integrity is: commit = tag)"
    say skip "$STEP" "no ALLOWED_SIGNERS"
fi

# -- 5 install: venv, package, link -----------------------------------------------------------------
begin "5/6 install" "venv, pip, link"
mkdir -p "$BIN_DIR"
if [[ -e "$LINK" || -L "$LINK" ]] && [[ "$(readlink "$LINK" || true)" != "$VENV/bin/$TOOL" ]]; then
    die 1 "refusing to replace $LINK: it is not the link this installer made (move it away first)"
fi
if [[ -d "$VENV" ]] && ! "$VENV/bin/python" -c '' 2>/dev/null; then
    say note "rebuilding the virtual environment (its Python is gone): $VENV"
    mv --backup=numbered -- "$VENV" "$VENV.broken"
fi
if [[ ! -x "$VENV/bin/python" ]]; then
    mkdir -p "$DATA_DIR"
    python3 -m venv "$VENV" || die 3 "cannot create $VENV - sudo apt install python3-venv"
fi
pip_install() {  # pip_install [index]: the release with its dependencies, then the release itself again
    if [[ -n "${PIP_INSTALL_CMD:-}" ]]; then
        # shellcheck disable=SC2086  # the test command is split into words on purpose
        PIP_INDEX_URL="${1:-}" $PIP_INSTALL_CMD "$VENV" "$SRC"
        return
    fi
    local pip=("$VENV/bin/python" -m pip install --quiet --disable-pip-version-check)
    [[ -n "${1:-}" ]] && pip+=(--index-url "$1")
    "${pip[@]}" "$SRC" && "${pip[@]}" --force-reinstall --no-deps "$SRC"
}
if [[ -n "$PACKAGE_INDEX" ]]; then
    say info "package index: $PACKAGE_INDEX"
    if ! pip_install "$PACKAGE_INDEX"; then
        [[ "$ALLOW_PUBLIC_INDEX" == yes ]] \
            || die 1 "installing from $PACKAGE_INDEX failed (ALLOW_PUBLIC_INDEX=no in $CONF)"
        say note "$PACKAGE_INDEX failed - falling back to PyPI (ALLOW_PUBLIC_INDEX=yes)"
        pip_install "" || die 1 "pip install of $TAG failed"
    fi
else
    pip_install "" || die 1 "pip install of $TAG failed"
fi
installed="$("$VENV/bin/$TOOL" --version 2>/dev/null || true)"
[[ "$installed" == "$TOOL ${TAG#v}" ]] || die 1 "tag $TAG installed, but the program reports \"$installed\""
ln -sfn -- "$VENV/bin/$TOOL" "$LINK"
done_step "$installed"

# -- 6 finish: copy of the installer, state, project steps ------------------------------------------
begin "6/6 finish" "install.sh copy, install.state, project steps"
if [[ "$SELF" != "$COPY" ]]; then
    cp -- "$SELF" "$COPY.new" && chmod 755 "$COPY.new" && mv -f -- "$COPY.new" "$COPY"
fi
{
    printf 'source=%s\n' "$KIND"
    printf 'url=%s\n' "$URL"
    printf 'tag=%s\n' "$TAG"
    printf 'commit=%s\n' "$COMMIT"
    printf 'signature=%s\n' "$SIGNATURE"
    printf 'date=%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
} > "$STATE.new" && mv -f -- "$STATE.new" "$STATE"
IFS=';' read -r -a runs <<<"$POST_INSTALL"
for run in "${runs[@]}"; do
    [[ -n "${run// /}" ]] || continue
    # shellcheck disable=SC2086  # the arguments of one run are split into words on purpose
    "$LINK" $run || say note "'$TOOL $run' failed - see above; the release itself is installed"
done
done_step "$(basename "$STATE")"

title "DONE"
info "$installed  ->  $LINK"
info "source: $KIND $URL, commit ${COMMIT:0:12}, signature $SIGNATURE"
if ! in_path "$BIN_DIR"; then
    note "$BIN_DIR is not in PATH yet - Ubuntu adds it at the next login; until then use $LINK"
elif [[ "$(command -v "$TOOL" || true)" != "$LINK" ]]; then
    note "in this shell '$TOOL' resolves to $(command -v "$TOOL"); the release is $LINK"
fi
