#!/usr/bin/env bash
# make.sh - write manifests/github.sha256 and manifests/forgejo.sha256 (bundle).
#
# Each manifest names the files a project copies unchanged from the bundle,
# under their path in the project, with the SHA-256 of the bundle file. A
# project copies its manifest to tools/bundle.sha256; tools/bundle_tests.py
# then skips the bundle tests while all these files are unchanged.
# Run after every change of a listed file; tests/test_manifests.py fails
# while a manifest is out of date. Normal user; writes only manifests/.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
# project path = bundle path
common=(
    "tools/output.sh=tools/output.sh"
    "tools/answers.sh=tools/answers.sh"
    "tools/same-code.sh=tools/same-code.sh"
    "tools/review.sh=tools/review.sh"
    "tools/pytest_progress.py=templates/pytest_progress.py"
    "tools/bundle_tests.py=templates/bundle_tests.py"
    "tests/test_review.py=tests/test_review.py"
)
write() {   # write MANIFEST PAIR...
    local out=$1 pair
    shift
    for pair in "$@"; do
        printf '%s  %s\n' "$(sha256sum "${pair#*=}" | cut -d ' ' -f 1)" "${pair%%=*}"
    done | sort -k 2 > "$out"
}
write manifests/github.sha256 "${common[@]}" \
    "tools/release.sh=tools/github/release.sh" \
    "tests/test_release_tools.py=tests/test_release_tools_github.py"
write manifests/forgejo.sha256 "${common[@]}" \
    "tools/release.sh=tools/release.sh" \
    "tests/test_release_tools.py=tests/test_release_tools.py"
# templates/install.sh: a project edits only the project block, so the manifest names the
# hash of the part after its end marker (bundle v28; check in a project with the command in
# handover chapter 9: sed '1,/^# --- end of project block/d' install.sh | sha256sum)
printf '%s  install.sh (after the project block)\n' \
    "$(sed '1,/^# --- end of project block/d' templates/install.sh | sha256sum | cut -d ' ' -f 1)" \
    > manifests/install-body.sha256
echo "manifests/github.sha256, manifests/forgejo.sha256 and manifests/install-body.sha256 written"
