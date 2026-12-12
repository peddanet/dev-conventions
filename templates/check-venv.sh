# check-venv.sh - block for the start of tools/check.sh (dev-conventions handover, chapter 5).
#
# Place it after the "cd" to the project root. An active venv is used as it
# is; otherwise .venv of the project is activated for this script only - the
# activation ends with the script, the calling terminal stays as it was.
# CI has no .venv and installs the tools directly. Nothing is created here.
if [[ -z "${VIRTUAL_ENV:-}" && -f .venv/bin/activate ]]; then
    # shellcheck disable=SC1091  # path chosen at run time
    source .venv/bin/activate
    echo "venv: .venv (activated for this check)"
fi
