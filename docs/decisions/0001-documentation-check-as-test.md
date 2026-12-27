# 0001 - The documentation check is a test, not an eighth gate

Date: 2026-12-27 (bundle v33). Status: valid.

## Context

Two chats asked for the same thing in different forms after the
documentation of a project had fallen behind its code. mediatools 1.32.3
had built it as a test inside the gate `tests`; the proposal from
session-snap was a gate `docs` of its own in `tools/check.sh`. The first
compares the state of a commit, the second also looked at the patch
(CHANGELOG, `patch.info`).

## Decision

* `tests/test_docs_current.py` runs every check, inside the gate `tests`.
* The rules about a change (documentation touched, decision named) run
  there too. Their exceptions stand as comments in `CHANGELOG.md`, not only
  in `patch.info`.
* Everything project specific stands in one file, `tools/docs_project.py`;
  the other files are copied byte for byte.

## Consequences

* It blocks like a gate: locally, in the pre-push hook, in `release.sh` and
  in CI. `check.sh`, the CI workflow, the texts "seven gates" and the
  recordings of the projects stay as they are.
* A finding appears as a failed test with one line per finding, not as a
  gate line of its own; `tools/build_docs.sh --check` shows only the
  documentation.
* The comments are part of the tree, so the check cache (one result per
  tree) stays right, and they survive a rebase and `git am`.

## Alternatives not chosen

* A gate `docs`: a change of `check.sh`, workflow, tests of the gate count
  and texts in every project, without checking anything more.
* Exceptions in `patch.info`: the file stays in the patch archive and is
  not in the repository, so neither a test nor CI can read it, and the
  owner's own changes have none.
* Exceptions as trailers of the commit message: not in the tree, so the
  check cache could take over a result that is no longer true, and a check
  before the commit could not see them.
* A project block inside every script, as in `install.sh`: four files to
  carry over at each new bundle version instead of none.
