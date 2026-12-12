#!/usr/bin/env bash
# release.sh - integrate a branch and publish releases of this project (git-flow).
#
# Generic for Python projects with a src layout whose pyproject.toml reads
# the version from the package (version = { attr = "<pkg>.__version__" }).
#
# Usage:  tools/release.sh [patch|minor|major] [-m MESSAGE] [--yes]
#                          [--release-now=A] [--merge-only=A] [--publish=A]
#                          [--install=A] [--review=R] [--sign=S] [--test-workers=W]
#         tools/release.sh --resume | --abandon
#
# The script looks at the current branch and does what fits it:
#
#   feature/<name>  rebases the branch onto develop, runs the quality gates
#                   and merges it into develop (--no-ff). Then it asks
#                   "Build the release now?": answer n to collect further
#                   features on develop first, y to release at once.
#   develop         releases the features collected on develop: asks for
#                   the version part (default minor) and the release message.
#   hotfix/<name>   releases an urgent fix, always as a patch, into main and
#                   back into develop. Branch it from main (git switch -c
#                   hotfix/<name> main) - it must not contain unreleased
#                   features of develop.
#   main            refused; main only receives releases.
#
# A release:
#
#   1. computes the version from the newest tag vX.Y.Z on main and the part
#      (patch 1.1.2 -> 1.1.3, minor -> 1.2.0, major -> 2.0.0); never edit
#      __version__ by hand,
#   2. sets __version__ and the CHANGELOG heading "## [X.Y.Z] - <date>"
#      (CHANGELOG.md must describe the change under "## [Unreleased]"),
#   3. runs all quality gates (tools/check.sh) BEFORE anything is merged,
#      then the review in Beyond Compare if REVIEW is show or gate,
#   4. commits, merges into main with the message "<tool> X.Y.Z:
#      <release message>" and tags vX.Y.Z with the same annotation
#      (signed with git tag -s when SIGN says so),
#   5. brings develop up to main and checks with tools/same-code.sh that
#      main, develop and the tag hold bit-identical code (after a hotfix
#      while develop collects features: main and the tag),
#   6. asks before pushing main, develop and the tag, then before running
#      ./install.sh vX.Y.Z; afterwards it shows the installed version.
#
# Options:
#   patch|minor|major  version part; given on a feature branch it also
#                      answers "Build the release now?" with yes
#   -m, --message TEXT release message (one line); asked for if missing
#   -y, --yes          answer every question with yes (needs -m); without
#                      a part, develop releases a minor version
#   --release-now=A, --merge-only=A, --publish=A, --install=A
#                      answer of that question for this run: yes | no | ask
#                      (MERGE_ONLY answers "Push develop to origin?" after a
#                      feature that is not released yet)
#   --review=R         review before the merge (bundle v29): off (default) |
#                      show (open tools/review.sh) | gate (open it and ask
#                      "Reviewed and OK?" - always a person, also with --yes)
#   --sign=S           sign the release tag (bundle v29): auto (default: when
#                      git config user.signingkey is set) | yes (required) | no
#   --test-workers=W   test workers of check.sh: free | all | <number> | ask
#   --resume           continue a run that stopped at the push or the
#                      installation (bundle v23)
#   --abandon          give up such a run: local main, develop and the tag
#                      back to the state of origin
#   -h, --help         this text
#
# Resume: once the push question is answered, the run notes its step in
# .git/release-state (text, KEY<TAB>VALUE, never executed). If the push or
# the installation fails there, the local commits and the tag stay and
# --resume continues at that step (it first checks that origin and the
# local main, develop and tag are still where the state says); --abandon
# undoes the local release. While a state exists, a new run is refused.
#
# Answers given in advance (bundle v22, tools/answers.sh): every question
# except the version part and the release message can be answered before
# the run - built-in defaults RELEASE_NOW=yes MERGE_ONLY=yes PUBLISH=ask
# INSTALL=yes REVIEW=off SIGN=auto TEST_WORKERS=free, then ~/.config/dev-conventions/release.conf
# (all projects), then ~/.config/<tool>/release.conf (this project), then
# the options above. The run says at its start which answers apply; an
# answer given in advance is printed instead of asked.
#
# Nothing leaves the machine before a push question is answered with y. If
# a step fails, the script stops and prints how to undo the local changes.
#
# Runs as a normal user; needs git with stored Forgejo credentials.
# CHECK_CMD replaces tools/check.sh, INSTALL_CMD replaces ./install.sh
# (used by the tests), REVIEW_CMD replaces tools/review.sh.
set -euo pipefail
if [[ ! -f "$(dirname "${BASH_SOURCE[0]}")/output.sh" ]]; then
    echo "release.sh: tools/output.sh is missing - copy tools/output.sh of the dev-conventions bundle" >&2
    exit 2
fi
# shellcheck source=tools/output.sh disable=SC1091  # path chosen at run time
source "$(dirname "${BASH_SOURCE[0]}")/output.sh"
if [[ ! -f "$(dirname "${BASH_SOURCE[0]}")/answers.sh" ]]; then
    echo "release.sh: tools/answers.sh is missing - copy tools/answers.sh of the dev-conventions bundle" >&2
    exit 2
fi
# shellcheck source=tools/answers.sh disable=SC1091  # path chosen at run time
source "$(dirname "${BASH_SOURCE[0]}")/answers.sh"

cd "$(git rev-parse --show-toplevel)"
STATE="$(git rev-parse --git-dir)/release-state"   # resume (bundle v23)
TOOL="$(sed -n 's/^name = "\(.*\)"/\1/p' pyproject.toml | head -n 1)"
attr='s/^version = { *attr = "\([A-Za-z0-9_]*\)\.__version__" *}/\1/p'
PKG="$(sed -n "$attr" pyproject.toml | head -n 1)"
INIT="src/$PKG/__init__.py"
CHANGELOG="CHANGELOG.md"
CHECK_CMD="${CHECK_CMD:-tools/check.sh}"
INSTALL_CMD="${INSTALL_CMD:-./install.sh}"
REVIEW_CMD="${REVIEW_CMD:-tools/review.sh}"

die() { printf '%s✘ release.sh: %s%s\n' "$R$B" "$*" "$X" >&2; exit 1; }
tree() { git rev-parse "$1^{tree}"; }

[[ -n "$TOOL" && -n "$PKG" && -f "$INIT" ]] \
    || die "pyproject.toml must name the project and read the version from src/<pkg>/__init__.py"
[[ -x tools/same-code.sh ]] || die "tools/same-code.sh is missing"

# finish - result block at every end after the start: DONE or FAILED
DONE_TEXT="" STARTED=false
finish() {
    local code=$1
    $STARTED || return 0
    title "Result"
    if ((code == 0)); then
        info "${G}${B}DONE${X}  ${DONE_TEXT:-nothing left to do}"
    else
        info "${R}${B}FAILED${X}  the message above names what is unchanged and how to undo"
    fi
}
on_exit() {
    local code=$?
    if ((code)) && [[ -f "$STATE" ]]; then
        note "stopped at: the $(state_get STAGE) of $(state_get TAG) - local main, develop and the tag are kept"
        note "continue there: tools/release.sh --resume    give up: tools/release.sh --abandon"
    fi
    finish "$code"
}
trap on_exit EXIT

# --- resume: state after the push question (.git/release-state) --------------------
STATE_KEYS=(STAGE TAG MAIN DEVELOP ORIGIN_MAIN ORIGIN_DEVELOP BRANCH)
STAGE="" TAG="" MAIN="" DEVELOP="" ORIGIN_MAIN="" ORIGIN_DEVELOP=""
# state_save STAGE - note the next step (push or install) and the built refs
state_save() {
    local key
    STAGE="$1"
    for key in "${STATE_KEYS[@]}"; do printf '%s\t%s\n' "$key" "${!key:-}"; done >"$STATE.tmp"
    mv "$STATE.tmp" "$STATE"
}
# state_get KEY - one value of the state file
state_get() {
    awk -F '\t' -v k="$1" '$1 == k { print substr($0, length(k) + 2); exit }' "$STATE" 2>/dev/null
}
# state_load - read the state file (only the known keys; never executed)
state_load() {
    local key value
    while IFS=$'\t' read -r key value; do
        case " ${STATE_KEYS[*]} " in
            *" $key "*) printf -v "$key" '%s' "$value" ;;
            *) die "$STATE: unknown line '$key' - delete the file and start again" ;;
        esac
    done <"$STATE"
}
# step_push / step_install - the two steps that can be resumed
step_push() {
    git push origin main develop "$TAG"
    pass "$TAG is on origin" ""
    DONE_TEXT="$TAG released and on origin"
    state_save install
}
step_install() {
    if [[ "$INSTALL_CMD" == ./install.sh && ! -x ./install.sh ]]; then
        # no installer in this project (e.g. a tool run from its clone): no question (v28)
        note "this project has no ./install.sh - nothing to install"
    elif ask INSTALL "Install $TAG now (./install.sh $TAG)?"; then
        $INSTALL_CMD "$TAG"
        "$HOME/.local/bin/$TOOL" --version \
            || note "Warning: $HOME/.local/bin/$TOOL --version failed" >&2
    else
        note "Install later with: ./install.sh $TAG"
    fi
    DONE_TEXT="$TAG released and on origin"
    rm -f "$STATE"
}

# ask KEY QUESTION - succeeds for y/Y (also j/J); --yes answers yes, an answer
# given in advance (tools/answers.sh, key KEY) is printed instead of asked,
# end of input is no.
ask() {
    local answer=""
    if $YES; then echo "$2 [y/N] y"; return 0; fi
    # shellcheck disable=SC2153  # ANSWER is declared in tools/answers.sh
    case "${ANSWER[$1]}" in
        yes) echo "$2 [y/N] y  $(ts "(given: $1=yes, ${ANSWER_FROM[$1]})")"; return 0 ;;
        no)  echo "$2 [y/N] n  $(ts "(given: $1=no, ${ANSWER_FROM[$1]})")"; return 1 ;;
    esac
    attention "$2"
    read -r -p "$2 [y/N] " answer || answer=""
    [[ "$answer" =~ ^[jJyY]$ ]]
}

# review_step BASE BRANCH - review in Beyond Compare before a merge (answer
# REVIEW, bundle v29): off = nothing, show = open tools/review.sh, gate = open
# it and ask "Reviewed and OK?" (a person answers, --yes does not). Once per
# run. Fails only when the gate is answered with no.
REVIEWED=false
review_step() {
    local mode="${ANSWER[REVIEW]}" answer=""
    [[ "$mode" != off ]] || return 0
    if $REVIEWED; then note "review: done before in this run"; return 0; fi
    REVIEWED=true
    if [[ "$REVIEW_CMD" == tools/review.sh && ! -x tools/review.sh ]]; then
        [[ "$mode" == show ]] || die "REVIEW=gate, but tools/review.sh is missing - copy it from the dev-conventions bundle"
        note "REVIEW=show, but tools/review.sh is missing - no review"
        return 0
    fi
    info "Review $1 -> $2 (REVIEW=$mode)"
    # shellcheck disable=SC2086  # REVIEW_CMD may carry arguments
    if ! $REVIEW_CMD "$1" "$2"; then
        [[ "$mode" == show ]] || die "the review of $2 could not be opened - nothing merged"
        note "the review could not be opened - going on (REVIEW=show)"
    fi
    [[ "$mode" == gate ]] || return 0
    attention "Reviewed and OK?"
    read -r -p "Reviewed and OK? [y/N] " answer || answer=""
    [[ "$answer" =~ ^[jJyY]$ ]]
}

# sign_decide - whether the release tag is signed (answer SIGN, bundle v29)
SIGN_TAG=false
sign_decide() {
    local key
    key="$(git config user.signingkey || true)"
    case "${ANSWER[SIGN]}" in
        yes) [[ -n "$key" ]] || die "SIGN=yes, but git config user.signingkey is empty - nothing changed"
             SIGN_TAG=true ;;
        auto) [[ -z "$key" ]] || SIGN_TAG=true ;;
        *) SIGN_TAG=false ;;
    esac
}
# tag_create TAG SUBJECT UNDO - the annotated release tag, signed if decided
tag_create() {
    if ! $SIGN_TAG; then
        git tag -a "$1" -m "$2"
        [[ "${ANSWER[SIGN]}" == no ]] || note "$1 is not signed: git config user.signingkey is empty"
        return 0
    fi
    git tag -s "$1" -m "$2" || die "signing $1 failed (key: $(git config user.signingkey)) - undo with: $3"
    if [[ -n "$(git config gpg.ssh.allowedSignersFile || true)" ]]; then
        git verify-tag "$1" >/dev/null 2>&1 || die "$1 is signed, but git verify-tag refuses it - undo with: $3"
        pass "$1 is signed and verified" ""
    else
        pass "$1 is signed" ""
        note "git config gpg.ssh.allowedSignersFile is not set - the signature was not checked here"
    fi
}

# --- options -----------------------------------------------------------------
PART="" MESSAGE="" YES=false OPTIONS=() RESUME=false ABANDON=false
while (($#)); do
    case "$1" in
        patch|minor|major) PART="$1" ;;
        -m|--message) (($# >= 2)) || die "-m needs a text"; MESSAGE="$2"; shift ;;
        -y|--yes) YES=true ;;
        --resume) RESUME=true ;;
        --abandon) ABANDON=true ;;
        --release-now=*|--merge-only=*|--publish=*|--install=*|--review=*|--sign=*|--test-workers=*)
            key="${1%%=*}" key="${key#--}" key="${key//-/_}"
            OPTIONS+=("${key^^}=${1#*=}") ;;
        -h|--help) awk 'NR > 1 && /^#/ { sub(/^# ?/, ""); print; next } NR > 1 { exit }' "$0"
                   exit 0 ;;
        *) die "usage: tools/release.sh [patch|minor|major] [-m MESSAGE] [--yes]" ;;
    esac
    shift
done
if $YES && ! $RESUME && ! $ABANDON && [[ -z "$MESSAGE" ]]; then die "--yes needs the release message: -m \"...\""; fi
answers_load || exit 2
for option in "${OPTIONS[@]}"; do
    answer_set "${option%%=*}" "${option#*=}" "option" || exit 2
done
# check.sh reads the number of test workers from the environment
if [[ "${ANSWER_FROM[TEST_WORKERS]}" != default ]]; then export TEST_WORKERS="${ANSWER[TEST_WORKERS]}"; fi
info "answers: $(answers_line)"

# --- a stopped run: resume or abandon it -------------------------------------------
if [[ -f "$STATE" ]] && ! $RESUME && ! $ABANDON; then
    die "a release run stopped at the $(state_get STAGE) of $(state_get TAG)
continue it: tools/release.sh --resume    or give it up: tools/release.sh --abandon"
fi
if $ABANDON || $RESUME; then
    STARTED=true
    [[ -f "$STATE" ]] || die "nothing to resume or abandon - no stopped run ($STATE)"
    state_load
    if $ABANDON; then
        if [[ "$STAGE" == push ]]; then
            git switch --quiet main
            git reset --quiet --hard "$ORIGIN_MAIN"
            git branch --quiet -f develop "$ORIGIN_DEVELOP"
            git tag -d "$TAG" >/dev/null 2>&1 || true
            DONE_TEXT="abandoned: local main and develop are back at the state of origin, $TAG deleted"
        else
            DONE_TEXT="the stopped run is forgotten; $TAG was already pushed - nothing undone"
        fi
        rm -f "$STATE"
        exit 0
    fi
    [[ -z "$(git status --porcelain)" ]] || die "uncommitted changes - commit or stash them first"
    git fetch --quiet --tags origin
    if [[ "$STAGE" == push ]]; then
        [[ "$(git rev-parse origin/main)" == "$ORIGIN_MAIN" && "$(git rev-parse origin/develop)" == "$ORIGIN_DEVELOP" ]] \
            || die "main or develop changed on origin since the stop - tools/release.sh --abandon, then start again"
        [[ "$(git rev-parse main)" == "$MAIN" && "$(git rev-parse develop)" == "$DEVELOP" \
           && "$(git rev-parse "$TAG^{commit}" 2>/dev/null)" == "$MAIN" ]] \
            || die "local main, develop or $TAG are not where the stopped run left them"
    fi
    title "Resume $TAG at: the $STAGE"
    [[ "$STAGE" != push ]] || step_push
    step_install
    exit 0
fi

# --- starting point ------------------------------------------------------------
STARTED=true
[[ -z "$(git status --porcelain)" ]] || die "uncommitted changes - commit or stash them first"
sign_decide
BRANCH="$(git rev-parse --abbrev-ref HEAD)"
case "$BRANCH" in
    feature/?*) KIND=feature ;;
    hotfix/?*)  KIND=hotfix ;;
    develop)    KIND=develop ;;
    main)       die "main only receives releases - use feature/<name>, develop or hotfix/<name>" ;;
    *)          die "branch $BRANCH: expected feature/<name>, develop or hotfix/<name>" ;;
esac
if [[ "$KIND" == hotfix && -n "$PART" && "$PART" != patch ]]; then
    die "a hotfix is always a patch release"
fi

git fetch --quiet --tags origin
for branch in main develop; do
    git switch --quiet "$branch"
    git merge --quiet --ff-only "origin/$branch" \
        || die "$branch differs from origin/$branch - clean that up first"
done
git switch --quiet "$BRANCH"
git merge-base --is-ancestor main develop \
    || die "develop does not contain main (hotfix not merged back?) - merge main into develop first"

LAST="$(git describe --tags --abbrev=0 --match 'v[0-9]*.[0-9]*.[0-9]*' main 2>/dev/null)" \
    || die "no release tag vX.Y.Z on main"
grep -q "^__version__ = \"${LAST#v}\"$" "$INIT" \
    || die "$INIT does not say ${LAST#v} (version of $LAST) - was it changed by hand?"

UNDO_DEVELOP="git switch develop && git reset --hard origin/develop"

# --- feature: rebase, gates, merge into develop ----------------------------------
if [[ "$KIND" == feature ]]; then
    title "Integrate $BRANCH"
    info "Feature $BRANCH: rebase onto develop"
    if ! git rebase --quiet develop; then
        git rebase --abort
        die "rebase of $BRANCH onto develop has conflicts - nothing changed; resolve with:
  git rebase develop   (fix the files, git add ..., git rebase --continue)
and start tools/release.sh again"
    fi
    $CHECK_CMD || die "quality gates failed on $BRANCH - develop is unchanged"
    review_step develop "$BRANCH" || die "not reviewed as OK - develop is unchanged"
    git switch --quiet develop
    git merge --quiet --no-ff "$BRANCH" -m "Merge $BRANCH into develop"
    pass "$BRANCH is merged into develop (locally)" ""
    if [[ -z "$PART" ]] && ! ask RELEASE_NOW "Build the release now?"; then
        if ask MERGE_ONLY "Push develop to origin?"; then
            git push origin develop
        else
            note "Not pushed. Later with: git push origin develop"
            note "Discard the merge with: $UNDO_DEVELOP"
        fi
        note "Delete the feature branch with: git branch -d $BRANCH"
        exit 0
    fi
    KIND=develop
    BRANCH=develop
fi

# --- release: version, message, gates --------------------------------------------
if [[ "$KIND" == develop ]]; then
    [[ "$(tree develop)" != "$(tree main)" ]] \
        || die "develop holds the same code as main - nothing to release"
else
    shared="$(comm -12 <(git rev-list main..develop | sort) <(git rev-list "main..$BRANCH" | sort))"
    [[ -z "$shared" ]] || die "$BRANCH contains unreleased commits of develop - a hotfix
must start from main: git switch -c hotfix/<name> main  (then git cherry-pick the fix)"
    PART="patch"
fi
if [[ -z "$PART" ]]; then
    if $YES; then PART=minor; else
        attention "Release part patch/minor/major?"
        read -r -p "Release part patch/minor/major [minor]: " PART || PART=""
        PART="${PART:-minor}"
    fi
fi
IFS=. read -r MAJOR MINOR PATCH <<<"${LAST#v}"
case "$PART" in
    patch) PATCH=$((PATCH + 1)) ;;
    minor) MINOR=$((MINOR + 1)); PATCH=0 ;;
    major) MAJOR=$((MAJOR + 1)); MINOR=0; PATCH=0 ;;
    *)     die "release part must be patch, minor or major, not '$PART'" ;;
esac
VERSION="$MAJOR.$MINOR.$PATCH"
TAG="v$VERSION"
git rev-parse --quiet --verify "refs/tags/$TAG" >/dev/null && die "tag $TAG exists already"
# the [Unreleased] section must describe the change
awk '/^## \[Unreleased\]/ { inside = 1; next } /^## \[/ { inside = 0 }
     inside && NF { found = 1 } END { exit !found }' "$CHANGELOG" \
    || die "$CHANGELOG: nothing under ## [Unreleased] - describe the change first"
if [[ -z "$MESSAGE" ]]; then
    attention "Release message (one line)?"
    read -r -p "Release message (one line): " MESSAGE || MESSAGE=""
fi
[[ -n "${MESSAGE//[[:space:]]/}" ]] || die "the release message is empty"
SUBJECT="$TOOL $VERSION: $MESSAGE"
title "Release $TAG"
info "Release: $LAST -> $TAG from $BRANCH - $MESSAGE"

sed -i "s/^__version__ = .*/__version__ = \"$VERSION\"/" "$INIT"
sed -i "0,/^## \[Unreleased\]$/s//## [Unreleased]\n\n## [$VERSION] - $(date +%F)/" "$CHANGELOG"
if ! $CHECK_CMD; then
    git checkout -- "$INIT" "$CHANGELOG"
    die "quality gates failed - nothing was released; develop and main are as before
(a feature merged just now stays in develop; undo it with: $UNDO_DEVELOP)"
fi
if ! review_step main "$BRANCH"; then
    git checkout -- "$INIT" "$CHANGELOG"
    die "not reviewed as OK - nothing was released; develop and main are as before
(a feature merged just now stays in develop; undo it with: $UNDO_DEVELOP)"
fi

# --- release: commit, main, tag, develop -----------------------------------------
git commit --quiet -am "$TOOL $VERSION"
git switch --quiet main
git merge --quiet --no-ff "$BRANCH" -m "$SUBJECT"
UNDO="git tag -d $TAG && git switch main && git reset --hard origin/main && $UNDO_DEVELOP"
tag_create "$TAG" "$SUBJECT" "git switch main && git reset --hard origin/main && $UNDO_DEVELOP"
git switch --quiet develop
if ! git merge --quiet --ff-only main 2>/dev/null; then
    if ! git merge --quiet --no-ff main -m "Merge $TAG into develop"; then
        git merge --abort
        die "main and $TAG are ready, but merging main into develop has conflicts. Resolve:
  git merge --no-ff main   (fix the files, git add ..., git commit)
  git push origin main develop $TAG
or undo everything with: $UNDO"
    fi
fi

# --- bit-identical? --------------------------------------------------------------
echo
if [[ "$(tree develop)" == "$(tree main)" ]] || [[ "$KIND" == develop ]]; then
    tools/same-code.sh main develop "$TAG" \
        || die "main, develop and $TAG differ - not pushed; undo with: $UNDO"
else
    tools/same-code.sh main "$TAG" || die "main and $TAG differ - not pushed; undo with: $UNDO"
    note "develop also holds the features that are not released yet."
fi

# --- push and install ------------------------------------------------------------
echo
if ! ask PUBLISH "Push main, develop and $TAG to origin?"; then
    note "Not pushed. Later with: git push origin main develop $TAG"
    note "Discard everything with: $UNDO"
    exit 0
fi
MAIN="$(git rev-parse main)" DEVELOP="$(git rev-parse develop)"
ORIGIN_MAIN="$(git rev-parse origin/main)" ORIGIN_DEVELOP="$(git rev-parse origin/develop)"
state_save push
step_push
[[ "$BRANCH" == develop ]] || note "Delete the hotfix branch with: git branch -d $BRANCH"
step_install
