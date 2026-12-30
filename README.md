# dev-conventions bundle v35 (2026-12-30)

Everything of the engineering conventions that can be copied unchanged into
another project. It replaces bundle v13 and with it the handovers v1 to v13 and
`directory-layout-rules_v2_2026-11-20`.

| File | Copy to | Purpose |
|---|---|---|
| `docs/dev-conventions-handover.md` and `docs/dev-conventions-handover.pdf` | - (reference) | all rules; read the PDF, attach the `.md` in a new chat with Claude. Since v29 without version in the names (git and the tag version them); `docs/build-pdf.sh` builds the PDF, `tests/test_handover_pdf.py` checks that it was built from exactly this Markdown |
| `tools/release.sh` | `tools/release.sh` | git-flow integration and release by branch type (Forgejo variant; dialogs in English since v10) |
| `tools/github/release.sh` | `tools/release.sh` (GitHub projects) | GitHub variant - pull requests, required checks, `--merge-only`; since v9 it polls for the registration of the checks and times every step; dialogs in English since v10 |
| `templates/install.sh` | `install.sh` (edit only the project block) | new in v28: stand-alone installer - one file, with or without a clone; sources in order (`--from`, clone origin, `install.conf`, project default, last install), commit check, SSH-signed tags, package index, copy of itself and `install.state` for updates |
| `templates/fork/check.sh`, `templates/fork/fork_privacy_scan.py`, `templates/fork/own_gates.py`, `templates/fork/pre-push.sh` | `check.sh`, `privacy_scan.py`, `own_gates.py`, `hooks/pre-push` of the orphan branch `tooling/gates` of a fork (edit only the project block of `check.sh`) | new in v30: private gates for a fork of someone else's project (handover chapter 14); `own_gates.py` new in v31; reading of tool reports new in v34; `tests/test_fork_gates.py` |
| `manifests/install-body.sha256` | - (compare) | new in v28: SHA-256 of `templates/install.sh` after the project block (`manifests/make.sh`) |
| `tests/test_install_template.py` | - | new in v28: 15 tests of the installer, without network |
| `tests/test_reference_apply_release.py` | - | new in v28: 4 tests of `--resume`/`--abandon` of the reference update script |
| `tests/test_versions.py` | - | new in v28: skill, handover and README name the same version; the reference SHA-256 values in the skill match |
| `tests/test_wording.py` | - | new in v29: no bare ambiguous word in any file of the bundle (handover chapter 10) |
| `tests/test_release_tools_github.py` | `tests/test_release_tools.py` | 51 tests of the GitHub variant with a fake `gh` that behaves like gh 2.45 and an origin that can refuse direct pushes; copied unchanged since v21 |
| `templates/check.sh` | `tools/check.sh` | new in v15: quality gates in the binding look, `--fast`, `--only <gate>`; adapt the gate commands, add the check cache |
| `tests/test_check_template.py` | - | new in v15: 9 tests of `check.sh` with fake gate tools and of `ci.yml` (since v17: each tree gated once) |
| `templates/pytest_progress.py` | `tools/pytest_progress.py` (loaded from `tests/conftest.py`) | new in v15: progress bar instead of pytest's dots, five slowest tests; since v21 the running module and pytest-xdist |
| `templates/bundle_tests.py` | `tools/bundle_tests.py` (loaded from `tests/conftest.py`) | new in v21: skips the tests of unchanged bundle files |
| `tools/answers.sh` | `tools/answers.sh` | new in v22: answers given in advance, sourced by `release.sh` and `check.sh`; since v29 the keys `REVIEW` and `SIGN` |
| `examples/release.conf.sample` | `~/.config/dev-conventions/release.conf` | new in v22: every answer key with its default |
| `manifests/github.sha256`, `manifests/forgejo.sha256` | `tools/bundle.sha256` | new in v21: files copied byte for byte with their SHA-256; `manifests/make.sh` writes them, `tests/test_manifests.py` checks them |
| `tests/test_pytest_progress.py` | - | new in v15: 2 tests of the plugin |
| `templates/ci.yml` | `.github/workflows/ci.yml` | new in v15: GitHub CI, job `gates (<python>)`, one step per gate; since v17 gates on pull requests only, release check on tags; set `PACKAGE` |
| `templates/check-venv.sh` | start of `tools/check.sh` | new: activates `.venv` for the check only |
| `templates/check-cache.sh` | into a project's own `tools/check.sh` | since v23: every gate once per tree; three blocks, places named in the file (the same code is in `templates/check.sh`) |
| `reference/mediatools-apply-release.sh` | - (reference) | new: update command of mediatools 1.14.0 (newer release, then patch archives); since v24 archives applied before and `mv --backup=numbered` (from filetag); since v25 nothing deleted, applied before also by blob hashes; since v28 `--resume`/`--abandon` after a stopped release |
| `tools/same-code.sh` | `tools/same-code.sh` | bit-identity check (`Bit-identical: YES`/`NO`, English since v10) |
| `tools/output.sh` | `tools/output.sh` | shared output library (title, stage, pass/fail/skip, bar, ...), sourced by every script; in `tools/` since v16 (v14/v15: `templates/output.sh`) |
| `templates/output-demo.sh` | - (reference; `bash templates/output-demo.sh`, `--fail`, `--units`, `NO_COLOR=1`) | new in v13: binding format template of the console output of all projects; `--units` since v24 |
| `tests/test_output_demo.py` | - | 7 tests of the template and the library |
| `tools/review.sh` | `tools/review.sh` | new in v10: four-eyes review, two refs as real copies in Beyond Compare with named sides |
| `tests/test_review.py` | `tests/` | new in v10: 4 tests of `review.sh` with a fake `bcompare` |
| `tests/test_release_tools.py` | `tests/test_release_tools.py` | 24 tests of the Forgejo variant; self-contained (pytest) |
| `templates/selfrestart.py` | `src/<package>/core/selfrestart.py` | new: live update of a running job (handover chapter 13); set `PACKAGE` |
| `tests/test_selfrestart_template.py` | `tests/` | new: 6 tests of the template; when copied, import the module from the package instead of the template path |
| `templates/autostart.desktop` | `src/<package>/data/autostart.desktop` (replace the placeholders) | new in v35: autostart entry for a tool that starts at login, also with an encrypted home folder (handover chapter 2, rule 16) |
| `tests/test_autostart_template.py` | - | new in v35: 5 tests of the entry with the real generator of systemd |
| `templates/docs_project.py` | `tools/docs_project.py` (edit it) | new in v33: documents, references, command line and generators of the project for the documentation checks (handover chapter 16) |
| `templates/docs_state.py`, `templates/docs_names.py`, `templates/docs_links.py`, `templates/docs_change.py` | `tools/` | new in v33: the documentation checks |
| `templates/build_docs.sh` | `tools/build_docs.sh` | new in v33: brings generated files, images and PDFs up to date; `--check`, `--all` |
| `templates/test_docs_current.py` | `tests/test_docs_current.py` | new in v33: runs every check in the gate `tests` |
| `manifests/docs.sha256` | `tools/docs.sha256` | new in v33: the byte-identical files of the documentation checks |
| `tests/test_docs_templates.py` | - | new in v33: 28 tests of the documentation checks and the build script |
| `docs/CONTRIBUTING-release-section.md` | into `CONTRIBUTING.md` | release procedure; replace `<tool>` |

New in v35: a tool that starts at login. On a machine with an encrypted home
folder (fscrypt) the folder can still be locked when systemd turns autostart
entries into user units; an entry in `~/.config/autostart` is then never
started. Rule 16 in chapter 2: a machine-wide entry in `/etc/xdg/autostart`
whose `Exec=` starts `/bin/sh` and not a file of the home folder, because
systemd also leaves out an entry whose program it cannot find; installed
once with `sudo`, checked after the next login. Template
`templates/autostart.desktop`, tested with the real generator.
`tools/bundle.sha256` of the projects stays.

New in v34: gates that read a tool's report. `cargo audit` wrote log
warnings about an unreadable CA certificate into its JSON report, and the
security gate of a fork stopped with a JSON error. The rule in chapter 5 is
independent of the language: log lines around a report do no harm, a report
that cannot be read fails the gate, and the gate shows what the tool
printed. `templates/fork/check.sh` got `json_report` for it;
`templates/fork/own_gates.py` (Python and shell) no longer passes when a
checker stopped before it had checked anything. Chapter 14 says how to
install an own CA certificate readable for everyone. Forks copy both files
again; `tools/bundle.sha256` of the projects stays.

New in v33: chapter 16 of the handover, documentation in step with the
code. `tests/test_docs_current.py` runs in the gate `tests` and fails while
a module, public class, command, option or configuration key is not in its
reference document, a relative link does not resolve, or a generated file,
an image or a PDF was not built from the committed sources. A change that
adds lines under `### Added` or `### Changed` must also change the
documentation and name its decision record, or say in a comment of the
changelog why not. `tools/build_docs.sh` brings the built files up to date.
Tests isolate `HOME` (chapter 5). The reason for a test instead of an
eighth gate is the first decision record, `docs/decisions/0001-documentation-check-as-test.md`.
No file that projects copied byte for byte before changed,
`tools/bundle.sha256` stays.

New in v32: chapter 15 of the handover, design and architecture. Published
interfaces (command line, exit codes, file formats, importable names) are
defined first and only extended in a compatible way; each module hides one
design decision, the core does not import input and output, and every
module can be tested alone; the limits of pylint's design checker are never
raised; load-bearing decisions get a record in `docs/decisions/`; and an
existing, tested module is changed only after a discussion, with an agreed
scope, unchanged existing tests and a review. Texts only - no script,
template or test changed, `tools/bundle.sha256` of the projects stays.

New in v31: chapter 14 completed. The fork's privacy scan also holds our
added lines and our commit messages to the wording rule. A fork of a
project without checks of its own sets `UPSTREAM_CHECKS=no` in `check.sh`:
then `templates/fork/own_gates.py` runs pycodestyle, pylint, mypy, bandit
and shellcheck on the files we changed and counts only the findings in the
lines we added; upstream's code is never reformatted, and the tests gate
runs `TESTS` or is skipped with its reason.

New in v30: chapter 14 of the handover, forks of other people's projects
(reference: the fork of pivot). Upstream's rules win and nothing of the
conventions enters a pull request; the gates live on an orphan branch of
the fork, checked out as a worktree, with the templates in
`templates/fork/` (`check.sh`, `fork_privacy_scan.py` with `--tool` and
`--own-since`, `pre-push.sh`). The fork's privacy scan reads only the shared
and the project's lists and only our own changes; its security gate fails
only on advisories that upstream's lock file does not already have.

New in v29: every project's privacy scan reads one shared deny, allow and
source list in `~/.config/dev-conventions/privacy/` in addition to its own
(handover chapter 5). Both `release.sh` variants can open the review in
Beyond Compare before the merge - `REVIEW=off` (default), `show` or `gate`,
where `gate` asks "Reviewed and OK?" - and sign the release tag with the SSH
key git is told to use (`SIGN=auto`, `yes`, `no`; chapter 7). Two ambiguous
English words may no longer stand alone in any repository text
(`tests/test_wording.py`). The handover is `docs/dev-conventions-handover.md`
with its PDF next to it, both without version in their names; a test checks
that the PDF was built from exactly this Markdown, so an outdated PDF cannot
be pushed. The PDF of v26 left the repository.

New in v28: the installer is a bundle file (`templates/install.sh`, handover
chapter 6): one file, downloaded alone or in a clone, installs a release tag
from the first source that answers - so a user without a clone gets
updates, and a project can name GitHub first and its Forgejo mirror second.
It checks the commit of the tag and, when the project names signers, the
SSH signature of the tag. The rules on secrets in the keyring and on
third-party upstream tools, which stood only in the account skill, are now
in the handover (chapter 2, rules 14 and 15), and a new rule keeps
repository, tag, artifact and skill in step (chapter 10). `release.sh` asks
no install question in a project without `./install.sh`; the GitHub variant
ends every CI job with a last progress line; the reference update script
continues or gives up a release that stopped half-way (`--resume`,
`--abandon`). Merge commits stay as decided in v24.

New in v27: the bundle applies its own rules to itself. `scripts/check.sh`
runs the seven gates of the handover (privacy, shell, format, lint, types,
security, tests) with the development venv, parallel tests on the free
threads and the check cache, so the pre-push hook after a green run repeats
only privacy and shell. The privacy gate also reads private term sources
(`~/.config/dev-conventions/privacy/sources.txt`): the names of the folders
below a given place and further term files, for terms that a tool derives
itself and that stand in no list file.

New in v26: the bundle is public. Its texts name no private host, folder or
single tool's notes; every project README shows how it is built (handover
chapter 2, rule 13; recording script `templates/showcase.tape`). The
repository checks itself before every push - see "This repository" below.

## This repository

Files of the repository itself, not for copying into projects:

| File | Purpose |
|---|---|
| `scripts/check.sh` | gates of this repository: privacy, shell, format, lint, types, security, tests (since v27 the seven gates of the handover) |
| `scripts/privacy_scan.py` | privacy gate: files, paths, PDFs, commit messages, identities against the local deny lists and the private term sources |
| `pyproject.toml` | not a package: the extra `dev` with the tools of the gates and their settings |
| `tests/conftest.py` | loads the progress bar `templates/pytest_progress.py` for the bundle's own tests |
| `.githooks/pre-push` | runs `scripts/check.sh` before every push |
| `examples/privacy/*.sample.txt` | samples of the local deny list, allow list and term sources |

Setup once per clone (normal user; writes the git configuration of the
clone, the venv `.venv` in the clone and files below
`~/.config/dev-conventions/`). The scan also reads the lists of every other
own tool (`~/.config/<tool>/privacy/`, e.g. mediatools) and, if it exists,
`~/.config/dev-conventions/privacy/sources.txt` (sample
`examples/privacy/sources.sample.txt`); a scan without any term fails:

~~~bash
cd ~/Projects/dev-conventions && \
    git config core.hooksPath .githooks && \
    python3 -m venv .venv && \
    .venv/bin/pip install -e '.[dev]' && \
    mkdir -p ~/.config/dev-conventions/privacy && \
    cp --update=none examples/privacy/denylist.sample.txt ~/.config/dev-conventions/privacy/denylist.txt && \
    cp --update=none examples/privacy/allowlist.sample.txt ~/.config/dev-conventions/privacy/allowlist.txt && \
    chmod 600 ~/.config/dev-conventions/privacy/*.txt && \
    scripts/check.sh
~~~

Needs `python3` with `venv` and the system tools `shellcheck` and `pdftotext`
(`sudo apt install python3-venv shellcheck poppler-utils` - sudo because apt
writes to `/usr`); pytest, pytest-xdist, pycodestyle, pylint, mypy and
bandit come from the extra `dev` into `.venv`.

New in v25: the update command deletes nothing. After a run without
error, stale downloads and old apply scripts move to the releases folder
like used archives (`mv --backup=numbered`, report in English with
`LC_ALL=C`); an archive with only `blob=` lines is recognised as applied
before. The handover PDF of v25 is in `docs/` (handover chapter 12).

New in v24: lessons from filetag and the decisions on merging. A program
that works on several units shows the list with a heading, names every
unit with its number before its progress, ends each unit and the run with
one result line and names the cause a helper program gave
(`templates/output-demo.sh --units`). The update command moves an archive
that was applied before without a question and keeps older deliveries
(`mv --backup=numbered`; `reference/mediatools-apply-release.sh`). The
handover says per transition whether it is a merge commit or a
fast-forward, gives every feature branch one owner who keeps it current
by rebase, forbids foxtrot merges, and names the GitHub settings
"Require linear history" (off), merge commits only (squash and rebase
merging off) and "Require branches to be up to date" (on). Size limits
of `find` are written in bytes. No file that projects copy byte for byte
changed (handover chapters 2, 3, 9 to 12).

New in v23: everything can be resumed. `check.sh` notes every passed
gate for exactly the checked content (`.git/checked-gates`) and skips it
next time, so a stopped run starts at the first gate that has not passed;
a code change runs all gates again. `release.sh` notes every step after the
local build in `.git/release-state`; after a failure `tools/release.sh
--resume` continues there with the same commit (no new CI run), `--abandon`
undoes the local build. `cp --update=none` replaces `cp -n` in the
instructions. Handover chapters 5 and 11.

New in v22: every question of `release.sh` and `check.sh` except the
version part and the release message can be answered before the run
(`tools/answers.sh`): built-in defaults `RELEASE_NOW=yes MERGE_ONLY=yes
PUBLISH=ask INSTALL=yes TEST_WORKERS=free`, then
`~/.config/dev-conventions/release.conf`, then `~/.config/<tool>/release.conf`,
then options such as `--publish=no` or `--test-workers=all`; the sample is
`examples/release.conf.sample`. The tests take the free threads without a
question. The time measurement lists the waiting for answers - also the
question of `check.sh` - apart from the tool's own time ("Total (tool)").
`tools/pytest_progress.py` keeps pytest-xdist quiet. The handover exists
again as PDF (handover chapters 5 and 11).

New in v21: one CI run per GitHub release instead of three. The GitHub
`release.sh` builds the merges, the release commit and the tag locally
like the Forgejo variant, lets GitHub check exactly that commit once
through the pull request of `release/X.Y.Z` and then pushes it atomically
to `main`, `develop` and the tag. When a rule wants pull requests, it
merges them as before; when somebody else pushed meanwhile, it publishes
nothing and puts local `main`/`develop` back. `tools/check.sh` runs the
tests on the free threads (asks in a terminal; all threads in CI;
`CHECK_WORKERS`), with `pytest-xdist`. The tests of byte-identical bundle
files are skipped (`tools/bundle.sha256`, `tools/bundle_tests.py`). Every
question rings the bell and raises a desktop notice (`attention` in
`tools/output.sh`). The progress bar names the running module.
`reference/mediatools-apply-release.sh` keeps the colours on the terminal
and writes the log without codes. Handover chapters 5 and 11.

New in v20: the GitHub `release.sh` counts only the required checks of a
pull request (`gh pr checks <PR> --required`). When develop holds nothing
new, `merge/vX.Y.Z` is the tagged commit, and v19 took the finished tag run
on it for the checks of the pull request and tried to merge too early.

New in v19: the GitHub `release.sh` shows what it waits for. While GitHub
has not registered the checks it prints every answer of `gh` and a line
every `RELEASE_HEARTBEAT` seconds (default 30); while the checks run, one
progress line per CI job whenever its step changes (bar of the finished
steps, done/total, running step such as `gate: tests`, seconds since the
job started), repeated every `RELEASE_HEARTBEAT` seconds. It no longer
uses `gh pr checks --json`, which gh 2.45 (Ubuntu 24.04, Pop!_OS) lacks -
v15 to v18 waited 600 s in silence there. The release tests set
`NO_COLOR=1`; they failed in CI, where `FORCE_COLOR=1` is set.

New in v18: the compiled Python files that v17 carried by mistake
(`__pycache__/*.pyc`) are removed; a `.gitignore` keeps them out.

New in v17: `templates/ci.yml` gates each tree once - the gates run on pull
requests into `main`/`develop` only (the required checks), a tag gets only
the short release check (tag on `main`, tag = version), branch pushes start
no run, the pip cache is kept. One step per gate stays: finer messages, not
more runs. v15/v16 also gated every push to `main`/`develop` and every tag,
about twice the runs per release.

New in v16: `tools/output.sh` moved from `templates/` into `tools/`, so it
comes with the scripts that need it; both `release.sh` variants,
`same-code.sh` and `review.sh` print in the binding look and end with a
result block `DONE`/`FAILED`; the GitHub `release.sh` watches the release
check of a tag like the checks of a pull request.

New in v15: the look reaches the scripts - `templates/check.sh` (gates as
stages with one result line each, `--only <gate>` for CI),
`templates/pytest_progress.py` (progress bar), `templates/ci.yml` (one CI
step per gate) and the GitHub `release.sh`, which sources `tools/output.sh`
and watches the checks itself (one line per change, heartbeat every 2 min,
failed log of a red check). A script whose `tools/output.sh` is missing
stops with exit 2. The Forgejo install command below also leaves out the
two new template tests.

New in v14: the helpers of the format template are the shared library
`templates/output.sh` (copied as `tools/output.sh`); the template sources
it. The places of the bundle (repository and tags, tarball, artifact) are
named in the handover (chapter 10) and the skill (section 0). The Forgejo
install command below leaves out `tests/test_output_demo.py`, which needs
the `templates/` folder.

New in v13: `templates/output-demo.sh`, the binding format template of
the console output (block titles, numbered stages, PASS/FAIL/SKIP lines,
test progress, CI lines, time measurement, result block). Colours never
with `NO_COLOR` (wins over `FORCE_COLOR`), else with `FORCE_COLOR` or a
terminal; log files plain (handover chapter 2, rule 12).

New in v12: the GitHub `release.sh` retries `gh pr create` and
`gh pr merge` up to five times, `RELEASE_RETRY_PAUSE` seconds apart
(default 10), and stops without a pull request number; every child
process in the bundled tests has a time limit of 300 s;
`templates/check-cache.sh` works without `.git` (handover chapters 5, 11).

New in v11: line length 120 in every project, set explicitly for
pycodestyle (`--max-line-length=120` in `check.sh`) and pylint
(`[tool.pylint.format] max-line-length = 120` in `pyproject.toml`)
(handover chapter 5). Scripts and tests are unchanged since v10.

New in v10: every project is English only - dialogs, messages,
documentation, comments, names, test data (handover chapter 2, rule 11).
All dialogs of `release.sh` (both variants), `same-code.sh` and the
reference update script are English now; questions end in `[y/N]`, `j` is
still accepted. `tools/review.sh <base> <branch>` replaces
`git difftool --dir-diff`: it prints what it compares, copies both refs
into folders named after ref and hash (no symbolic links into the working
tree) and titles both sides in Beyond Compare (handover chapter 8).

New in v9: the GitHub `release.sh` no longer sleeps a fixed time after a
push; it asks GitHub every `RELEASE_POLL` seconds (default 5) until the
checks are registered, at most `RELEASE_WAIT` seconds (default 600, was a
fixed pause of 30 s), then watches them. Every long step prints its
duration, and the end of the run lists all steps and the total (handover
chapter 11). The Forgejo `release.sh` and `same-code.sh` are unchanged.

New in v8: the privacy gate fails without a deny list and checks author,
committer and tagger (no-reply addresses only); no-reply git identity per
clone and globally; tests isolated from the real desktop with bounded
waits; at most three tags per push; instructions one command per line
with every option explained (handover chapters 3, 5, 10, 11).

New in v7: a repository is complete - every run-time file is a real file
in it, every local file has a sample in `examples/`, and the developer
guide says where each goes (handover chapter 2, rule 10); `check.sh`
checks each tree in full only once (chapter 5, `templates/check-cache.sh`).
Scripts and tests are unchanged since v6.

New in v6: shellcheck is the quality gate `shell` of `tools/check.sh` (CI
installs it); `check.sh` activates the development venv itself; GitHub
variant of `release.sh` and the update script of mediatools as tested
references (handover "Changes since v5"). New in v5: no loose files in the home directory - downloads and hand-over
archives go to `~/Downloads`, temporary work into `mktemp -d` (handover
chapter 2, rule 9). New in v4: who decides the version part, patch archive
with `patch.info`, Forgejo vs GitHub, the two-step `<tool> update`, live
update of a running process.

The Forgejo `tools/release.sh` has no `--merge-only` yet; it follows when
the Forgejo reference project adopts the update command.

Not included, because they contain project-specific names and rules and are
adapted per project (handover, Appendix C): `tools/check.sh`,
`tools/privacy_scan.py`, `.githooks/pre-push`, `install.sh`.

Requirements of `release.sh`: `pyproject.toml` with `name = "..."` and
`version = { attr = "<package>.__version__" }`, `src/<package>/__init__.py`,
`CHANGELOG.md` with `## [Unreleased]`, `tools/check.sh`, an `install.sh`
that accepts a tag, a remote `origin` with `main`, `develop` and a first tag
`vX.Y.Z`.

Install into a Forgejo project, as normal user (writes only into the
project; `--exclude` leaves out the GitHub variant and the template test,
which needs the `templates/` folder - an omission of the v4/v5 chain):

~~~bash
cd ~/Projects/<tool> && \
    git switch develop && \
    git pull --ff-only && \
    git switch -c feature/conventions && \
    tar -xzf ~/Downloads/dev-conventions-bundle_v26_2026-11-30.tar.gz \
        --strip-components=1 -C . \
        --exclude=dev-conventions/tools/github \
        --exclude=dev-conventions/tests/test_release_tools_github.py \
        --exclude=dev-conventions/tests/test_selfrestart_template.py \
        --exclude=dev-conventions/tests/test_output_demo.py \
        --exclude=dev-conventions/tests/test_check_template.py \
        --exclude=dev-conventions/tests/test_pytest_progress.py \
        dev-conventions/tools dev-conventions/tests && \
    chmod +x tools/release.sh tools/same-code.sh && \
    python3 -m pytest -q tests/test_release_tools.py
~~~

The template (`templates/selfrestart.py`) is copied by hand, because its
place in the package differs per project.

For a GitHub project, copy `tools/github/release.sh` to `tools/release.sh`
and `tests/test_release_tools_github.py` to `tests/test_release_tools.py`
(unchanged since v21). Every project: `manifests/<platform>.sha256` to
`tools/bundle.sha256`, `templates/pytest_progress.py` and
`templates/bundle_tests.py` to `tools/`, and check the copy with
`sha256sum -c tools/bundle.sha256` (handover Appendix C, item 34).
