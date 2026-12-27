## Integrating and releasing (`tools/release.sh`)

All steps run as a normal user. `tools/release.sh` looks at the current
branch and does what fits it; the quality gates always run before anything
is merged, and nothing is pushed or installed without a question.

| Current branch   | What the script does                                                   |
|------------------|------------------------------------------------------------------------|
| `feature/<name>` | rebase onto `develop`, gates, merge `--no-ff` into `develop`, then asks "Build the release now?" |
| `develop`        | release of the collected features: asks the part (default minor) and the release message |
| `hotfix/<name>`  | patch release into `main` and back into `develop`                       |
| `main`           | refused                                                                |

A release computes the version from the newest tag on `main` and the part
(`patch` 1.1.2 -> 1.1.3, `minor` -> 1.2.0, `major` -> 2.0.0; never edit
`__version__` by hand), sets the CHANGELOG heading, runs the gates, merges
into `main` with the message `<tool> X.Y.Z: <release message>`, tags
`vX.Y.Z` with the same annotation, brings `develop` up to `main`, checks
with `tools/same-code.sh` that `main`, `develop` and the tag are
bit-identical and then asks before the push and before `./install.sh vX.Y.Z`.

### Feature (normal case)

~~~bash
cd ~/Projects/<tool> && source .venv/bin/activate
git switch develop && git pull --ff-only && git switch -c feature/<short-name>
# ... change code and tests, add a CHANGELOG line under [Unreleased] ...
tools/check.sh && git add -A && git commit -m "<what and why>"
tools/release.sh
~~~

Answer `n` to "Build the release now?" to collect further features on
`develop` (optionally push `develop`); answer `y` to release at once. To
release the collected features later:

~~~bash
git switch develop && tools/release.sh
~~~

### Hotfix

A hotfix starts from `main`, so that it never ships unreleased features of
`develop`; the script refuses a hotfix branch that contains them.

~~~bash
git switch main && git pull --ff-only && git switch -c hotfix/<short-name>
# ... fix, test, CHANGELOG line under [Unreleased] ...
tools/check.sh && git add -A && git commit -m "Fix: <what>"
tools/release.sh -m "<release message>"
~~~

If `develop` already holds changes that conflict with the fix (often the
CHANGELOG), the script stops after tagging, leaves `main` and the tag local
and prints how to finish the merge into `develop` by hand.

### Without questions

~~~bash
tools/release.sh minor -m "<release message>" --yes
~~~

`--yes` answers every question with yes (release, push, install) and needs
`-m`. `tools/release.sh --help` lists all options.

`tools/same-code.sh A B [C ...]` answers YES or NO for any branches, tags
or commits: equal tree hashes mean identical files, even though the commit
hashes of merges differ.

`tools/review.sh <base> <branch>` shows a branch against its base in
Beyond Compare before it is released: both sides as real copies in folders
named after ref and commit, with the ref, hash and subject in the title.

### Which part?

| Part | The change ... |
|---|---|
| `patch` | corrects wrong behaviour; only tests, scripts or documentation |
| `minor` | adds something usable; everything that worked before still works |
| `major` | makes something that worked before stop working or behave differently |

The effect decides, not the place of the change; several rows: the highest.

### Patches from outside

Patches delivered by Claude come as archive `<tool>-<kind>-<name>.tar.gz`
with the patches and `patch.info` (branch, base and result hashes, part,
release message), never with a version number. `<tool> update` first
installs a newer release if there is one, then asks once whether to apply
the archive, checks the hashes, applies it with `git am` on its branch and
runs `tools/release.sh` with the part and message from `patch.info`.

### Documentation

The documentation changes in the same branch as the code;
`tests/test_docs_current.py` checks it in the gate `tests`. A change with
lines under `### Added` or `### Changed` also changes a file below `docs/`
or `README.md` and adds or names a record in `docs/decisions/`. When there
is nothing to document or to decide, a comment below the entry says why:

~~~text
<!-- docs: none - <reason> -->
<!-- decision: 0007 -->
<!-- decision: none - <reason> -->
~~~

`tools/build_docs.sh` writes the generated files, renders changed diagrams
and builds changed PDFs; `tools/build_docs.sh --check` only lists what is
outdated.

### Gates before every push

`tools/check.sh` runs all gates, including `shell` (shellcheck over every
shell script; `sudo apt install shellcheck` once). It activates the
development venv `.venv` by itself, so no `source .venv/bin/activate` is
needed before it, before `git push` (pre-push hook) or before
`tools/release.sh`.
