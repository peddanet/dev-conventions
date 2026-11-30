#!/usr/bin/env bash
# output-demo.sh - binding format template for the console output of all
# tool projects: how one complete run of "<tool> update" -> tools/release.sh
# looks (update step, check.sh gates, pull request checks, release,
# install, time measurement). It only prints; nothing is run, nothing is
# changed. All names, numbers, times and URLs are invented.
#
#   bash templates/output-demo.sh             # pass run
#   bash templates/output-demo.sh --fail      # a failing gate
#   bash templates/output-demo.sh --units     # a loop over several units (since v24)
#   NO_COLOR=1 bash templates/output-demo.sh  # how a log file looks
#
# What is binding is the look: block titles (cyan, "══"), numbered stages
# ("▶ [n/7]"), one result line per stage (green PASS, red FAIL, yellow
# SKIP and notes, dim details, duration on the right), the progress bar of
# the tests, one line per change while CI runs. The content of each line
# follows the scripts of this bundle.
#
# --units shows a program that works on a list of units (files, downloads,
# ...): the list is announced with a heading that says what happens to it,
# each unit is named with its number and the total before its progress,
# progress lines stand below it, each unit ends with one result line
# (outcome, the essential fact, duration), a failing unit names the cause
# the tool received from its helper program, and the run ends with the
# counts per outcome and the total time (handover chapter 2, rule 12).
#
# The helpers come from tools/output.sh (in the bundle and in a project,
# next to the scripts that source it). Colours: never when NO_COLOR is set
# (it wins over FORCE_COLOR); else when FORCE_COLOR is set or standard
# output is a terminal. Log files are plain text without colour codes.
set -euo pipefail

FAIL_DEMO=0
[[ "${1:-}" == "--fail" ]] && FAIL_DEMO=1

# shellcheck source=tools/output.sh
source "$(dirname "${BASH_SOURCE[0]}")/../tools/output.sh"

# ---------------------------------------------------------------------------
if [[ "${1:-}" == "--units" ]]; then
    title "Analysing 5 file(s) with demo-model on demo-host"
    info "1  lorem-ipsum.mp4        412.7 MiB"
    info "2  dolor-sit.mp4           88.1 MiB"
    info "3  amet-empty.mp4           0 bytes"
    info "4  consectetur.mp4        1.2 GiB"
    info "5  adipiscing.mp4         230.4 MiB"

    stage "File 1/5" "lorem-ipsum.mp4"
    detail "sending file (412.7 MiB)"
    detail "frame 1/6 · 2/6 · 3/6 · 4/6 · 5/6 · 6/6"
    pass "done: Lorem ipsum dolor sit amet" "3:12"

    stage "File 2/5" "dolor-sit.mp4"
    detail "reading the video duration (ffprobe)"
    fail "failed: the video duration cannot be read" "0:04"
    detail "ffprobe: [mov,mp4,m4a,3gp,3g2,mj2 @ 0x5580] moov atom not found"
    detail "ffprobe: dolor-sit.mp4: Invalid data found when processing input"

    stage "File 3/5" "amet-empty.mp4"
    skip "skipped: empty file (0 bytes)" "0:00"

    stage "File 4/5" "consectetur.mp4"
    detail "sending file (1.2 GiB)"
    detail "frame 1/6 · 2/6 · 3/6 · 4/6 · 5/6 · 6/6"
    pass "done: Consectetur adipiscing elit" "8:51"

    stage "File 5/5" "adipiscing.mp4"
    detail "sending file (230.4 MiB)"
    detail "frame 1/6 · 2/6 · 3/6 · 4/6 · 5/6 · 6/6"
    pass "done: Sed do eiusmod tempor" "3:33"

    title "Result  ${R}FAILED${C}  1 of 5 files failed"
    info "Result: 3 done, 1 failed, 1 skipped - 15:40 total"
    info "failed: dolor-sit.mp4 (moov atom not found)"
    info "log:    ~/.local/state/demo-tool/logs/analyse_2026-11-30_00-21-07.log"
    exit 1
fi

# ---------------------------------------------------------------------------
title "demo-tool update  (installed 1.15.3, newest v1.15.3)"
info "download folder: 1 patch archive"
info "  ${B}pending${X}  feature  release-progress   demo-tool-feature-release-progress.tar.gz"
info "  ${D}old copy demo-tool-feature-release-progress (1).tar.gz  (removed at the end)${X}"
info "feature/release-progress apply and publish as patch? [y/N] ${B}y${X}"
pass "base tree 2595e0b equals develop" "guard"
pass "4 patches applied, result tree 7c01d2e" "guard"

# ---------------------------------------------------------------------------
title "Quality gates (local)  tree 7c01d2e · Python 3.12.3 · .venv"
detail "check cache: tree not seen before - full run"

stage "[1/7] privacy" "tools/privacy_scan.py"
info "413 terms, 26 allowed phrases · 1 287 files · 62 commit messages · tags · identities"
pass "0 findings" "0:02"

stage "[2/7] shell" "shellcheck · 7 scripts"
pass "0 findings" "0:01"

stage "[3/7] format" "pycodestyle · max line 120"
pass "0 findings in 214 files" "0:03"

stage "[4/7] lint" "pylint src tests tools · max line 120"
pass "rated 10.00/10" "0:41"

stage "[5/7] types" "mypy"
pass "no issues in 122 source files" "0:09"

stage "[6/7] security" "bandit -r src"
pass "0 findings  (8 config notes hidden)" "0:04"

stage "[7/7] tests" "pytest · 446 tests · coverage ≥ 90 %"
bar 120 446 "0:19"
bar 240 446 "0:38   slow: test_apply_release.py (13 tests, 14 s)"
bar 360 446 "0:57"
if [[ $FAIL_DEMO -eq 1 ]]; then
    bar 446 446 "1:16"
    fail "445 passed, 1 failed" "1:16"
    printf '\n  %s── failure ─────────────────────────────────────────────────%s\n' "$R" "$X"
    info "${B}tests/test_shrink_run.py::test_hevc_files_are_recorded${X}"
    detail "    assert \"(at plan time)\" in caplog.text"
    detail "    AssertionError: 'to encode: 2 files, 0.0 GiB' does not contain it"
    printf '  %s────────────────────────────────────────────────────────────%s\n' "$R" "$X"
    title "Result  ${R}FAILED${C} at gate tests - nothing pushed, develop unchanged"
    info "undo: git switch develop && git branch -D feature/release-progress"
    info "log:  ~/.local/state/demo-tool/logs/apply-release_2026-11-25_19-40-02.log"
    exit 1
fi
bar 446 446 "1:16"
pass "446 passed · coverage 95.57 %" "1:16"
detail "slowest: test_apply_release.py::test_merge_only_archives_chain 4.1 s ·"
detail "         test_release_tools.py::test_feature_then_release_and_install 3.8 s"

printf '\n  %s%sAll 7 gates passed%s %s1:16 tests · 2:16 total · tree 7c01d2e stored in cache%s\n' \
    "$G" "$B" "$X" "$D" "$X"

# ---------------------------------------------------------------------------
title "Integrate feature/release-progress -> develop"
info "push feature/release-progress  ${D}(pre-push hook: cache hit, privacy + shell only)${X}"
pass "Pull Request #56 created" "https://example.invalid/pull/56"
pass "checks registered (polled every 5 s, at most 600 s)" "0:04"

stage "CI  run 45670011223" "2 jobs · required: gates (3.12), gates (3.14)"
ci 19:43:05 "gates (3.12)" "▶ started" ""
ci 19:43:05 "gates (3.14)" "▶ started" ""
ci 19:43:41 "gates (3.12)" "system tools" "${G}✔${X} $(ts 0:36)"
ci 19:43:44 "gates (3.14)" "system tools" "${G}✔${X} $(ts 0:39)"
ci 19:44:10 "gates (3.12)" "python tools" "${G}✔${X} $(ts 0:29)"
ci 19:44:15 "gates (3.12)" "gate: lint" "${G}✔${X} $(ts 0:48)"
ci 19:45:05 "gates (3.14)" "python tools" "${Y}… running 1:21${X}"
detail "              (one line per change; a heartbeat only every 2 min)"
ci 19:45:31 "gates (3.12)" "gate: tests" "${G}✔${X} $(ts 1:02)"
ci 19:45:31 "gates (3.12)" "" "${G}${B}PASS${X} $(ts 2:26)"
ci 19:47:05 "gates (3.14)" "python tools" "${Y}… running 3:21  ← slower than usual (0:30)${X}"
ci 19:47:30 "gates (3.14)" "python tools" "${G}✔${X} $(ts 3:46)"
ci 19:49:12 "gates (3.14)" "gate: tests" "${G}✔${X} $(ts 1:09)"
ci 19:49:12 "gates (3.14)" "" "${G}${B}PASS${X} $(ts 6:07)"
pass "all required checks green" "2:26 / 6:07"
note "gates (3.14): 'python tools' took 3:46 (usual 0:30) - pip built a wheel from source?"
note "merging pull request #56 failed (attempt 1/5), trying again"
pass "merged #56 into develop" "attempt 2/5"

# ---------------------------------------------------------------------------
title "Release v1.15.3 -> v1.15.4  (patch)"
info "version 1.15.4 · CHANGELOG [1.15.4] - 2026-11-25"
pass "gates on the release tree" "cache: 1:18 tests"
pass "Pull Request #57 release/1.15.4 -> main" "CI 2:31 / 2:40"
pass "merged · tag v1.15.4 · release check" "0:11"
pass "Pull Request #58 merge/v1.15.4 -> develop" "CI 2:29 / 2:35"

stage "Same code" "tools/same-code.sh main develop v1.15.4"
info "main     3f9a0c1…   develop  3f9a0c1…   v1.15.4  3f9a0c1…"
pass "Bit-identical: YES" ""

stage "Install" "./install.sh v1.15.4"
pass "demo-tool 1.15.4 -> ~/.local/bin/demo-tool" ""
skip "reload" "no long job running"

# ---------------------------------------------------------------------------
title "Time measurement"
timing "Answer to: apply and publish as patch?" "3 s"
timing "Gates feature/release-progress" "136 s"
timing "Push feature/release-progress" "2 s"
timing "Registration of the checks of PR #56" "4 s"
timing "Checks of PR #56" "367 s"
timing "Merge of PR #56" "12 s"
timing "Gates release/1.15.4" "78 s"
timing "Checks of PR #57" "160 s"
timing "Release check of v1.15.4" "11 s"
timing "Checks of PR #58" "155 s"
timing "Installation v1.15.4" "9 s"
printf '  %s%-44s %6s%s\n' "$B" "Total" "892 s" "$X"

title "Result  ${G}DONE${C}  v1.15.4 released and installed · 14:52 total"
info "applied:   feature/release-progress"
info "archive:   moved to ~/.local/share/demo-tool/releases/"
info "log:       ~/.local/state/demo-tool/logs/apply-release_2026-11-25_19-40-02.log"
