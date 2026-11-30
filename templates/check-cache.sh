# check-cache.sh - check cache for a project's own tools/check.sh (dev-conventions bundle).
#
# Since bundle v23 the cache is part of templates/check.sh and works per gate:
# a gate that passed for exactly this content, Python and packages is skipped,
# so after a stop the next run starts at the first gate that has not passed;
# a code change runs every gate again (handover chapter 5). A project whose
# check.sh was built from the three blocks of bundles v7-v22 (whole runs only,
# .git/checked-trees) replaces them with the three blocks below.
#
# Block 1: after the venv block, the tool checks and the option parsing
# (needs $ONLY), before the first gate.
# --- check cache: every gate once per tree (bundle v23) ---------------------------
# A gate that passed for exactly this content (tree of the working copy, with
# uncommitted and untracked files, .gitignore honoured), this Python and these
# installed packages is skipped; after a stop the next run therefore starts at
# the first gate that has not passed yet. A change of the code gives a new tree,
# and every gate runs again. privacy and shell always run (the privacy scan
# also reads commit messages and tags, which change without the tree).
# Stored in .git/checked-gates (lines "<tree> py<version> deps-<hash> <gate>",
# the last 500 kept); .git/checked-trees of bundles v7-v22 (whole runs) is
# still read. CHECK_FULL=1 runs every gate; CI (CI=true) and --only never use
# the cache. Without .git (unpacked archive) nothing is cached.
GITDIR="$(git rev-parse --git-dir 2>/dev/null || echo .git)"
CHECKED_GATES="$GITDIR/checked-gates"
CHECKED_TREES="$GITDIR/checked-trees"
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
# gate_passed GATE - succeeds when GATE passed before for this key
gate_passed() {
    [[ -n "$KEY" ]] || return 1
    if [[ -f "$CHECKED_GATES" ]] && grep -qxF "$KEY $1" "$CHECKED_GATES"; then return 0; fi
    [[ -f "$CHECKED_TREES" ]] && grep -qxF "$KEY" "$CHECKED_TREES"
}
# gate_remember GATE - note that GATE passed for this key
gate_remember() {
    [[ -n "$KEY" ]] || return 0
    { [[ -f "$CHECKED_GATES" ]] && tail -n 499 "$CHECKED_GATES"; echo "$KEY $1"; } >"$CHECKED_GATES.tmp"
    mv "$CHECKED_GATES.tmp" "$CHECKED_GATES"
}
KEY=""
if [[ -z "$ONLY" && "${CI:-}" != "true" && "${CHECK_FULL:-0}" != "1" ]]; then
    KEY="$(check_key)" || KEY=""
fi

# Block 2: in the loop over the gates, before a gate runs:
#     if [[ "$gate" != privacy && "$gate" != shell ]] && gate_passed "$gate"; then
#         skip "$gate" "passed before for this tree"
#         skipped=$((skipped + 1)) reused=$((reused + 1))
#         continue
#     fi
#
# Block 3: where a gate passed:
#     [[ "$gate" == privacy || "$gate" == shell ]] || gate_remember "$gate"
# and in the result block:
#     ((reused == 0)) || note "$reused gate(s) passed before for this tree (${KEY%% *}); CHECK_FULL=1 runs them again"
