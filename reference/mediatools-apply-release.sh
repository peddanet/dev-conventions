#!/usr/bin/env bash
# apply-release.sh - "mediatools update": install a newer release, then apply
# and release delivered patch archives (dev-conventions handover, chapter 12).
#
# Step 1 (everyone): compare the installed release with the newest tag
#   vX.Y.Z of the repository (git ls-remote, no clone needed). If it is
#   newer, install it - with ./install.sh of the clone if there is one, else
#   with pip into the venv of the running program - and ask a running shrink
#   to switch to it after its current file (mediatools reload).
# Step 2 (developer, needs the clone): patch archives in the download folder,
#   "mediatools-feature-<name>.tar.gz" or "mediatools-hotfix-<name>.tar.gz"
#   (browser copies "... (1).tar.gz": the newest copy is used). Each holds
#   the patches and patch.info (branch, base, base_tree or blob lines, tree,
#   release = patch|minor|major|none, message). Per archive one question;
#   then: guard (base branch equals origin and has the expected tree or
#   blobs) -> git switch -c <branch> <base> -> git am -> guard (result tree
#   or blobs) -> tools/release.sh <part> -m <message> --yes (release=none:
#   --merge-only --yes), which pushes, opens the pull requests, waits for
#   the checks, merges, tags, merges back, installs and reloads. Archives
#   with release=none are applied one after the other; the run ends after
#   the first archive that releases (the next one is built on its result).
#   Used archives move to the releases folder. After a run without error,
#   stale downloads (older copies, old versioned archives
#   "mediatools-hotfix-X.Y.Z-patch.tar.gz" of released versions) and old
#   apply scripts move there too - nothing is deleted (since v25).
#   An archive whose result tree (tree= in patch.info) is already in the
#   history of origin/<base> was applied before (by hand or by an earlier
#   run): no question, no guard - it moves to the releases folder and is
#   listed as "applied before". Without tree= the same holds when every
#   blob= line's "after" hash is already on origin/<base> (since v25).
#   Every move into the releases folder keeps an older delivery of the same
#   name as <name>.~N~ (mv --backup=numbered), and mv reports in English
#   (LC_ALL=C). (Since dev-conventions v24, from filetag 0.3.1/0.3.2.)
#   A release that tools/release.sh stopped half-way (its state in
#   .git/release-state) blocks every further archive: the run says so and
#   names "--resume" (continue at the stopped step, then the archive moves to
#   the releases folder) and "--abandon" (undo the local build; archive and
#   branch stay). Before tools/release.sh runs, .git/apply-release-archive
#   notes branch and archive, so --resume knows which archive it finishes
#   (since v28, from session-snap).
#
# Usage (normal user; git and gh act on your clone and with your GitHub
# login, nothing here needs root). The script ships inside the package:
#     mediatools update              # step 1, then ask per patch archive
#     mediatools update --list       # only show
#     mediatools update -y           # no questions
#     mediatools update --resume     # continue a stopped release (tools/release.sh --resume)
#     mediatools update --abandon    # give a stopped release up (tools/release.sh --abandon)
#   options: --downloads DIR (default ~/Downloads),
#            --repo DIR (default: the clone around this file, else
#            ~/Projects/mediatools)
# Environment (set by "mediatools update"): MEDIATOOLS_VENV (venv of the
# running program), MEDIATOOLS_VERSION (its version); MEDIATOOLS_REPO
# replaces the repository URL (tests).
#
# The script runs from a temporary copy, because the branch switches below
# and the installation rewrite this file while bash reads it. Every step is
# logged; the first failing command stops the script and names the step. On
# failure nothing in the download folder is removed, so the same command can
# be repeated.
set -Eeuo pipefail

# -- run from a temporary copy ----------------------------------------------
# Only the copy made here is ever deleted: the check compares $0 with the
# copy's own path, so values inherited by a nested call (e.g. the tests run
# by the pre-push hook) cannot make the script delete the original.
if [ "${APPLY_RELEASE_COPY:-}" != "$0" ]; then
  copy=$(mktemp /tmp/apply-release.XXXXXX.sh)
  cp "$0" "$copy"
  APPLY_RELEASE_ORIGIN="$(readlink -f "$0")" APPLY_RELEASE_COPY="$copy" \
    exec bash "$copy" "$@"
fi
trap 'rm -f -- "$APPLY_RELEASE_COPY"' EXIT
export -n APPLY_RELEASE_ORIGIN APPLY_RELEASE_COPY   # keep them from git hooks

# -- options -------------------------------------------------------------------
DL="$HOME/Downloads"
REPO=""
LIST=0
YES=0
RESUME=0
ABANDON=0
while [ $# -gt 0 ]; do
  case "$1" in
    --list) LIST=1 ;;
    -y|--yes) YES=1 ;;
    --resume) RESUME=1 ;;
    --abandon) ABANDON=1 ;;
    --downloads) DL="$2"; shift ;;
    --repo) REPO="$2"; shift ;;
    -h|--help) sed -n '2,/^set -Eeuo/{/^set -Eeuo/!p;}' "$APPLY_RELEASE_ORIGIN"; exit 0 ;;
    *) echo "unknown option: $1 (see --help)"; exit 2 ;;
  esac
  shift
done
if [ -z "$REPO" ]; then                     # the clone this script belongs to
  REPO=$(git -C "$(dirname "$APPLY_RELEASE_ORIGIN")" rev-parse --show-toplevel 2>/dev/null || true)
  [ -f "$REPO/src/mediatools/__init__.py" ] || REPO="$HOME/Projects/mediatools"
fi
[ $((RESUME + ABANDON)) -le 1 ] || { echo "--resume and --abandon exclude each other"; exit 2; }
CLONE=0
[ -d "$REPO/.git" ] && [ -f "$REPO/src/mediatools/__init__.py" ] && CLONE=1
# folders as in mediatools.core.datadir.DataDir: one folder from
# $MEDIATOOLS_HOME, the old folder while it still holds data, else XDG
LEGACY="$HOME/scripts/mediatools.d"
xdg_dir() {                                # $1 = value of the variable, $2 = default
  case "$1" in /*) echo "$1/mediatools" ;; *) echo "$2/mediatools" ;; esac
}
if [ -n "${MEDIATOOLS_HOME:-}" ]; then
  STATE_DIR="$MEDIATOOLS_HOME"; DATA_DIR="$MEDIATOOLS_HOME"
elif [ ! -e "$LEGACY/WHERE-IS-THE-DATA.txt" ] \
     && { [ -e "$LEGACY/logs" ] || [ -e "$LEGACY/state" ] || [ -e "$LEGACY/mediatools.ini" ]; }; then
  STATE_DIR="$LEGACY"; DATA_DIR="$LEGACY"
else
  STATE_DIR=$(xdg_dir "${XDG_STATE_HOME:-}" "$HOME/.local/state")
  DATA_DIR=$(xdg_dir "${XDG_DATA_HOME:-}" "$HOME/.local/share")
fi
ARCHIVE="$DATA_DIR/releases"
LOG_DIR="$STATE_DIR/logs"
LOG=""
NAME_RE='^mediatools-(feature|hotfix)-([A-Za-z0-9][A-Za-z0-9._-]*)( \([0-9]+\))?\.tar\.gz$'
OLD_RE='^mediatools-hotfix-([0-9]+\.[0-9]+\.[0-9]+)-patch( \([0-9]+\))?\.tar\.gz$'
STEP="start"

step() { STEP="$1"; echo; echo "=== $STEP"; }
# the commands that continue or give up a release stopped in the clone
stopped_hint() {
  [ -f "$REPO/.git/release-state" ] || return 0
  echo "a release stopped half-way in $REPO (.git/release-state):"
  echo "  continue it:  mediatools update --resume"
  echo "  give it up:   mediatools update --abandon"
}
# true if version $1 is lower than version $2
version_lt() { [ "$1" != "$2" ] && [ "$(printf '%s\n%s\n' "$1" "$2" | sort -V | head -1)" = "$1" ]; }
# value of key $2 in the patch.info file $1
info() { sed -n "s/^$2=//p" "$1" | head -n 1; }

# the installed release: the link of install.sh, the old link, else the caller
installed_version() {
  local program
  for program in "$HOME/.local/bin/mediatools" "$HOME/scripts/mediatools"; do
    if [ -x "$program" ]; then
      "$program" --version 2>/dev/null | awk '{print $2}' && return 0
    fi
  done
  echo "${MEDIATOOLS_VERSION:-0}"
}

# the repository URL: MEDIATOOLS_REPO, origin of the clone, or GitHub
repo_url() {
  if [ -n "${MEDIATOOLS_REPO:-}" ]; then echo "$MEDIATOOLS_REPO"; return; fi
  if [ "$CLONE" -eq 1 ]; then git -C "$REPO" remote get-url origin && return; fi
  echo "https://github.com/peddanet/mediatools.git"
}

# newest release tag vX.Y.Z of the repository (empty if none or unreachable)
newest_release() {
  git ls-remote --tags --refs "$1" 'v*' 2>/dev/null | sed 's#.*refs/tags/##' \
    | { grep -E '^v[0-9]+\.[0-9]+\.[0-9]+$' || true; } | sort -V | tail -n 1
}

# newest copy per archive name: lines "kind<TAB>name<TAB>path", oldest first
scan() {
  find "$DL" -maxdepth 1 -type f -name 'mediatools-*.tar.gz' -printf '%T@\t%p\n' \
    | while IFS=$'\t' read -r mtime path; do
        [[ "$(basename "$path")" =~ $OLD_RE ]] && continue
        [[ "$(basename "$path")" =~ $NAME_RE ]] || continue
        printf '%s\t%s\t%s\t%s\n' "${BASH_REMATCH[1]}" "${BASH_REMATCH[2]}" "$mtime" "$path"
      done | sort -t$'\t' -k2,2 -k3,3nr | awk -F'\t' '!seen[$1 FS $2]++' \
    | sort -t$'\t' -k3,3n | cut -f1,2,4
}

# old copies of each archive name and old versioned archives: one path per line
stale() {
  local released="$1"
  find "$DL" -maxdepth 1 -type f -name 'mediatools-*.tar.gz' -printf '%T@\t%p\n' \
    | sort -t$'\t' -k1,1nr | while IFS=$'\t' read -r _mtime path; do
        local base; base="$(basename "$path")"
        if [[ "$base" =~ $OLD_RE ]]; then
          version_lt "$released" "${BASH_REMATCH[1]}" || echo "$path"
        elif [[ "$base" =~ $NAME_RE ]]; then
          key="${BASH_REMATCH[1]}-${BASH_REMATCH[2]}"
          if [[ " ${SEEN:-} " == *" $key "* ]]; then echo "$path"; else SEEN="${SEEN:-} $key"; fi
        fi
      done
}

# move a file into the releases folder; an older delivery of the same name is
# kept as <name>.~N~, never overwritten (move, never delete); LC_ALL=C keeps
# the report of mv in English
to_releases() {
  mkdir -p "$ARCHIVE"
  LC_ALL=C mv -v --backup=numbered -- "$1" "$ARCHIVE/$(basename "$1" | sed 's/ ([0-9]*)//')"
}

# -- start ---------------------------------------------------------------------
[ "$(id -u)" -ne 0 ] || [ -n "${APPLY_RELEASE_ALLOW_ROOT:-}" ] \
  || { echo "do not run as root"; exit 1; }
if [ "$LIST" -eq 0 ]; then
  mkdir -p "$LOG_DIR"
  LOG="$LOG_DIR/apply-release_$(date +%Y-%m-%d_%H-%M-%S).log"
  # Colours stay on the terminal, the log is plain text (bundle v21): behind
  # tee standard output is a pipe, and tools/output.sh, pytest and others
  # colour only a terminal or with FORCE_COLOR; sed strips the codes for the log.
  if [ -t 1 ] && [ -z "${NO_COLOR:-}" ]; then export FORCE_COLOR=1; fi
  exec > >(tee >(sed -u 's/\x1b\[[0-9;]*m//g' >> "$LOG")) 2>&1
  # shellcheck disable=SC2154  # rc is assigned inside the trap string
  trap 'rc=$?; echo; echo "FAILED in step: $STEP (line $LINENO, exit code $rc)"; stopped_hint; echo "log: $LOG"' ERR
fi

# -- resume or abandon a stopped release (since v28) ----------------------------
MARK="$REPO/.git/apply-release-archive"
if [ $((RESUME + ABANDON)) -eq 1 ]; then
  [ "$CLONE" -eq 1 ] || { echo "--resume and --abandon need the clone ($REPO, or --repo DIR)"; exit 1; }
  [ -f "$REPO/.git/release-state" ] \
    || { echo "nothing to continue or give up: no stopped release in $REPO"; exit 1; }
  cd "$REPO"
  marked_branch="" marked_path=""
  [ -f "$MARK" ] && IFS=$'\t' read -r marked_branch marked_path < "$MARK"
  if [ "$RESUME" -eq 1 ]; then
    step "resume the stopped release"
    if [ "$YES" -eq 1 ]; then tools/release.sh --resume --yes; else tools/release.sh --resume; fi
    if [ -n "$marked_path" ] && [ -f "$marked_path" ]; then to_releases "$marked_path"; fi
    rm -f -- "$MARK"
    echo "applied: ${marked_branch:-the stopped release}"
  else
    step "abandon the stopped release"
    tools/release.sh --abandon
    rm -f -- "$MARK"
    echo "the archive stays in $DL and the branch ${marked_branch:-of the patch} stays in the clone;"
    if [ -n "$marked_branch" ]; then
      echo "to drop the branch (only if wanted): git switch develop && git branch -D $marked_branch"
    fi
  fi
  echo "log: $LOG"
  exit 0
fi

# -- step 1: newer release ------------------------------------------------------
URL="$(repo_url)"
INSTALLED="$(installed_version)"
NEWEST="$(newest_release "$URL")"
echo "installed release: $INSTALLED   (repository: $URL)"
if [ -z "$NEWEST" ]; then
  echo "newest release:    unknown (repository not reachable) - step 1 skipped"
elif version_lt "$INSTALLED" "${NEWEST#v}"; then
  echo "newest release:    $NEWEST - newer"
  if [ "$LIST" -eq 0 ]; then
    step "1 install $NEWEST"
    if [ "$CLONE" -eq 1 ] && [ -x "$REPO/install.sh" ]; then
      "$REPO/install.sh" "$NEWEST"
      program="$HOME/.local/bin/mediatools"
    else
      [ -n "${MEDIATOOLS_VENV:-}" ] || { echo "no venv of the running program known"; exit 1; }
      "$MEDIATOOLS_VENV/bin/python" -m pip install --quiet --disable-pip-version-check \
        --force-reinstall --no-deps "mediatools @ git+$URL@$NEWEST"
      program="$MEDIATOOLS_VENV/bin/mediatools"
    fi
    [ "$("$program" --version)" = "mediatools ${NEWEST#v}" ]
    INSTALLED="${NEWEST#v}"
    "$program" reload || true                # a running shrink switches after its file
  fi
else
  echo "newest release:    $NEWEST - installed"
fi

# -- step 2: patch archives -----------------------------------------------------
mapfile -t FOUND < <(scan)
mapfile -t STALE < <(stale "$INSTALLED")
echo "download folder:   $DL"
[ ${#FOUND[@]} -gt 0 ] || echo "patch archives:    none"
for line in "${FOUND[@]}"; do
  IFS=$'\t' read -r kind name path <<< "$line"
  printf '  pending  %-8s %-28s %s\n' "$kind" "$name" "$(basename "$path")"
done
for path in "${STALE[@]}"; do
  printf '  stale    %s\n' "$(basename "$path")"
done
for path in "$DL"/mediatools-hotfix-*-patch*.tar.gz; do
  if [ -f "$path" ] && [[ "$(basename "$path")" =~ $OLD_RE ]] \
     && version_lt "$INSTALLED" "${BASH_REMATCH[1]}"; then
    printf '  refused  %s (old format of releases before 1.14.0 - apply it with that release)\n' \
           "$(basename "$path")"
  fi
done
[ "$LIST" -eq 1 ] && exit 0

APPLIED=()
APPLIED_BEFORE=()
# true if the archive described by patch.info $1 is already on origin/$2:
# its result tree is in the history (tree=), or, without tree=, every blob=
# line's "after" hash is the file on origin/$2. grep without -q: with
# pipefail an early exit of grep would end git log with SIGPIPE.
applied_before() {
  local infofile="$1" base="$2" want bpath after found=0
  want="$(info "$infofile" tree)"
  if [ -n "$want" ]; then
    git log --format=%T "origin/$base" | grep -x -- "$want" >/dev/null
    return
  fi
  while read -r bpath _before after; do
    [ "$(git rev-parse --quiet --verify "origin/$base:$bpath" 2>/dev/null)" = "$after" ] || return 1
    found=1
  done < <(sed -n 's/^blob=//p' "$infofile")
  [ "$found" -eq 1 ]
}
if [ ${#FOUND[@]} -gt 0 ]; then
  [ "$CLONE" -eq 1 ] || { echo "patch archives need the clone ($REPO, or --repo DIR)"; exit 1; }
  cd "$REPO"
  git am --abort 2>/dev/null || true         # leftover of an interrupted earlier run
  [ -z "$(git status --porcelain)" ] || { echo "uncommitted changes in $REPO"; exit 1; }
  if [ -f .git/release-state ]; then
    echo "STOP: a release stopped in $REPO - no archive is applied"
    stopped_hint
    exit 1
  fi
fi
for line in "${FOUND[@]}"; do
  IFS=$'\t' read -r kind name path <<< "$line"
  dir=$(mktemp -d /tmp/mediatools-patch.XXXXXX)
  step "2 $(basename "$path")"
  tar -xzf "$path" -C "$dir"
  infofile="$(find "$dir" -name patch.info | head -n 1)"
  [ -n "$infofile" ] || { echo "no patch.info in $path"; exit 1; }
  branch="$(info "$infofile" branch)"; base="$(info "$infofile" base)"
  release="$(info "$infofile" release)"; message="$(info "$infofile" message)"
  [ "$branch" = "$kind/$name" ] || { echo "patch.info names $branch, the archive $kind/$name"; exit 1; }
  case "$release" in patch|minor|major|none) ;; *) echo "release=$release?"; exit 1 ;; esac
  echo "branch $branch from $base, release: $release - $message"
  # applied before (by hand or by an earlier run)?
  git fetch --quiet origin "$base"
  if applied_before "$infofile" "$base"; then
    echo "already applied: $branch"
    to_releases "$path"
    APPLIED_BEFORE+=("$branch")
    rm -rf "$dir"
    continue
  fi
  if [ "$YES" -eq 0 ]; then
    if [ "$release" = none ]; then question="merge into $base (no release)"; else
      question="apply and publish as $release"; fi
    read -r -p "$branch $question? [y/N] " answer || answer=""
    [[ "$answer" =~ ^[jJyY]$ ]] || { echo "skipped: $branch"; rm -rf "$dir"; continue; }
  fi

  git fetch --quiet --tags origin
  git switch --quiet "$base"
  git merge --quiet --ff-only "origin/$base"
  want="$(info "$infofile" base_tree)"
  if [ -n "$want" ]; then
    [ "$(git rev-parse "$base^{tree}")" = "$want" ] \
      || { echo "STOP: $base differs from the base of the patch (tree $want)"; exit 1; }
  fi
  while read -r bpath before _after; do
    [ "$(git rev-parse "$base:$bpath")" = "$before" ] \
      || { echo "STOP: $bpath on $base differs from the base of the patch"; exit 1; }
  done < <(sed -n 's/^blob=//p' "$infofile")
  if git rev-parse --quiet --verify "refs/heads/$branch" >/dev/null; then
    echo "STOP: branch $branch exists already - delete it: git branch -D $branch"; exit 1
  fi
  git switch --quiet -c "$branch" "$base"
  if ! git am --quiet "$(dirname "$infofile")"/*.patch; then
    git am --abort 2>/dev/null || true
    git switch --quiet "$base"
    git branch --quiet -D "$branch"
    echo "STOP: the patches do not apply onto $base; nothing changed"; exit 1
  fi
  want="$(info "$infofile" tree)"
  if [ -n "$want" ]; then
    [ "$(git rev-parse "HEAD^{tree}")" = "$want" ] \
      || { echo "STOP: result differs from the patch (tree $want) - check $branch"; exit 1; }
  fi
  while read -r bpath _before after; do
    [ "$(git rev-parse "HEAD:$bpath")" = "$after" ] \
      || { echo "STOP: $bpath after the patch differs - check $branch"; exit 1; }
  done < <(sed -n 's/^blob=//p' "$infofile")
  git log --oneline "$base..HEAD"

  printf '%s\t%s\n' "$branch" "$path" > "$MARK"   # for --resume after a stop
  if [ "$release" = none ]; then
    tools/release.sh --merge-only --yes
  else
    tools/release.sh "$release" -m "$message" --yes
  fi
  rm -f -- "$MARK"
  to_releases "$path"
  APPLIED+=("$branch")
  rm -rf "$dir"
  if [ "$release" != none ]; then
    [ "${line}" = "${FOUND[-1]}" ] || echo "further archives: run 'mediatools update' again"
    break
  fi
done

# -- tidy the download folder --------------------------------------------------------
# reached only after a run without error (set -e stops the script before);
# nothing is deleted - everything moves to the releases folder (since v25)
if [ ${#STALE[@]} -gt 0 ]; then
  step "move stale downloads to $ARCHIVE"
  for path in "${STALE[@]}"; do to_releases "$path"; done
fi
# per-version apply scripts of earlier releases and downloaded copies of this one
while IFS= read -r -d '' path; do
  to_releases "$path"
done < <(find "$DL" -maxdepth 1 -type f \( -name 'apply-mediatools-*.sh' -o -name 'apply-release*.sh' \) \
  ! -samefile "$APPLY_RELEASE_ORIGIN" -print0)

step "done"
if [ ${#APPLIED[@]} -gt 0 ]; then echo "applied: ${APPLIED[*]}"; else echo "no patch applied"; fi
if [ ${#APPLIED_BEFORE[@]} -gt 0 ]; then echo "applied before: ${APPLIED_BEFORE[*]}"; fi
echo "log: $LOG"
