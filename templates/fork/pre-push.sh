#!/usr/bin/env bash
# pre-push hook of a fork (template of the dev-conventions bundle v30, handover
# chapter 14): runs the private gates before every push. Copy to hooks/pre-push
# of the orphan branch tooling/gates.
# Enabled once per clone with: git config core.hooksPath <gates worktree>/hooks
# Never bypass it with --no-verify.
set -euo pipefail
exec "$(dirname "$(readlink -f "$0")")/../check.sh"
