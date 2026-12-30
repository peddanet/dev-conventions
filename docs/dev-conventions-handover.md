---
title: "Engineering Conventions and Workflow Handover"
subtitle: "Own command-line tools of peddanet - layout, git-flow release process, update command, live update, working with Claude (version 35)"
author: "peddanet"
date: "2026-12-30"
abstract: |
  This handover is the single valid collection of the conventions decided in
  the first tool project (on a self-hosted Forgejo) in November 2026. It replaces the handover of
  2026-11-20 (v1) and the separate directory layout rules (v2); other
  projects adopt it at their next release, and a new chat with Claude can
  continue from it without explanations. It defines the directory layout
  (XDG Base Directory Specification), the git-flow branching model, the
  single source of the version number, the quality gates and the
  installation pattern. The release process is new in this version:
  `tools/release.sh` recognises the type of the current branch, integrates
  feature branches into `develop` with rebase and a no-fast-forward merge,
  collects features until a release is wanted, releases `develop` or a
  hotfix with a release message as tag annotation, runs the quality gates
  before any merge and asks before pushing and installing. A chapter on the
  review with Beyond Compare and a chapter of lessons learnt from incidents
  are added. The protocol for working with Claude across chats now covers
  file-level verification with blob hashes and loud guards in command
  chains. The appendices contain both generic scripts, a migration
  checklist and the template files. Version 4 adds
  who decides the version part (Claude for its own patches, by the
  Semantic Versioning table), the differences between a Forgejo and a
  GitHub repository with branch protection, the two-step `<tool> update`
  command (install a newer release, then apply and release a delivered
  patch without further questions) and the pattern by which a running
  process switches to a newly installed release without losing work, as
  implemented in mediatools. Version 5 adds the rule that nothing is
  written loose into the home directory: downloads and hand-over files go
  to `~/Downloads`, temporary work to a folder the system cleans. Version 6
  makes shellcheck a quality gate of `tools/check.sh`, lets `check.sh`
  activate the development venv by itself and ships the GitHub variant of
  `tools/release.sh` and the update script of mediatools 1.14.0 as tested
  references. Version 7 adds the rule that a repository is complete: every
  file the program needs is a real file in it, every file that lives
  outside the clone has a sample with invented content, and the developer
  guide says where each local file goes; and `check.sh` checks each tree
  in full only once. Version 8 makes the privacy gate fail without a deny
  list and check the git identities, requires no-reply identities, keeps
  tests away from the real desktop with bounded waits, and sets the form
  of instructions: one command per line, every option explained.
  Version 9 lets the GitHub release script ask GitHub until the checks of
  a push are registered instead of sleeping a fixed time, and makes it
  print the duration of every step and a summary at the end. Version 10
  makes English binding for every project - dialogs, messages,
  documentation, comments and names - translates the remaining German
  dialogs of the bundle scripts, and adds `tools/review.sh`, which shows
  two refs in Beyond Compare as real copies with named sides. Version 11
  sets the line length of all projects to 120 characters for pycodestyle
  and pylint. Version 12 makes the GitHub release script retry the
  creation and the merge of a pull request and bounds every wait in the
  bundled tests. Version 13 adds the binding format template of the
  console output of all projects, `templates/output-demo.sh`. Version 14
  moves its helpers into the shared library `templates/output.sh` and
  names the places where the bundle is kept. Version 15 brings the look to
  the scripts: a template `templates/check.sh` with `--only <gate>`, a
  pytest progress plugin, a CI template with one step per gate, and a
  watcher of the checks in the GitHub release script. Version 16 brings
  the remaining scripts into that look (both `release.sh` variants with a
  result block, `same-code.sh`, `review.sh`), watches the release check of
  a tag with the same watcher and moves the library to `tools/output.sh`.
  Version 17 makes the CI template gate each tree once: the gates run on
  the pull request only, a tag gets the short release check, branch
  pushes start no run, and the pip cache is kept; one step per gate stays.
  Version 18 removes compiled Python files that v17 carried by mistake
  and adds a `.gitignore` so that they cannot come back. Version 19 makes
  the wait for GitHub visible: progress bars of the CI jobs with the
  running step, every answer of gh while the checks are not registered,
  and it no longer needs `gh pr checks --json` (missing in gh 2.45 of
  Ubuntu 24.04). Version 20 counts only the required checks of a pull
  request, so a finished tag run on the same commit no longer ends the
  wait too early. Version 21 needs one CI run per GitHub release instead
  of three: `release.sh` builds the merges, the release commit and the tag
  locally as on Forgejo, lets GitHub check exactly that commit once and
  then pushes it to `main` and `develop` (falling back to the merge of the
  pull requests when a rule demands them, and stopping when somebody else
  pushed meanwhile); the tests run on the free threads (asked for in a
  terminal) and on all threads of a CI runner; the tests of unchanged
  bundle files are skipped by a manifest; questions ring the terminal
  bell and raise a desktop notice; the progress bar names the running
  module. Version 22 lets every question except the version part and the
  release message be answered before the run - built-in defaults, a file
  for all projects, a file per project and options of `release.sh` - with
  the test workers taking the free threads without a question; and the
  time measurement lists the time spent waiting for answers apart from the
  time of the tool, so only the tool's own time counts as its duration.
  Version 23 makes every step resumable: `check.sh` remembers each passed
  gate for exactly the checked content, so the next run starts at the first
  gate that has not passed, and `release.sh --resume` continues a release
  that stopped after the local build at the step where it stopped, with the
  same commit and therefore without a new CI run.
  Version 24 adds four lessons from filetag and the decisions on merging:
  a program that works on several units names every unit with its number
  before its progress and ends it with one result line; the update command
  recognises an archive that was applied before and keeps an older
  delivery of the same name instead of overwriting it; the GitHub settings
  name "Require linear history" (off), the allowed merge method (merge
  commits only) and "Require branches to be up to date" (on); size limits
  of `find` are written in bytes. Chapter 3 now says per transition whether
  it is a merge commit or a fast-forward, that every feature branch has
  one owner who keeps it current by rebase, and why foxtrot merges cannot
  happen and must not.
  Version 25 makes the update command delete nothing: after a run without
  error, stale downloads and old apply scripts move to the releases folder
  like used archives; an archive known only by blob hashes is also
  recognised as applied before; `mv` reports in English.
  Version 26 makes the bundle public: it names no single tool's private
  notes any more, gets its own privacy gate (`scripts/check.sh`, the deny
  lists of all own tools) and a rule for showing the engineering workflow
  in every project's README (diagram, terminal recordings from demo data,
  CI badge).
  Version 27 lets the bundle apply its own rules: its gates are the seven
  gates of chapter 5 with the development venv, parallel tests and the
  check cache, and its privacy gate also reads private term sources, for
  terms that a tool derives itself and that stand in no list file.
  Version 28 makes the installer a bundle file: `templates/install.sh`
  installs a release tag with or without a clone, from several sources in
  order (command line, the clone's origin, `install.conf`, the project
  default, the last install), checks the commit of the tag and, when the
  project names signers, its SSH signature, and leaves a copy of itself
  for updates. It takes over the rules on secrets in the keyring and on
  third-party upstream tools that stood only in the account skill, and
  adds a rule that keeps repository, tag, artifact and skill in step.
  Version 29 lets every project's privacy scan read one shared deny,
  allow and source list in addition to its own, builds an optional review
  in Beyond Compare into both release scripts (off by default), signs the
  release tag with the SSH key that git is told to use, forbids two
  ambiguous bare words in every repository text, and keeps the handover
  Markdown and its PDF without version in their names next to each other,
  checked by a test that the PDF was built from exactly that Markdown.
  Version 30 adds chapter 14, forks of other people's projects: upstream's
  rules win, nothing of the conventions enters a pull request, the gates
  live on an orphan branch of the fork with templates in `templates/fork/`,
  the privacy scan reads only the shared and the project's lists and only
  our own changes, the security gate fails only on new advisories, and the
  fork of pivot is the worked reference.
  Version 31 completes chapter 14: the fork's privacy scan also holds our
  added lines and commit messages to the wording rule, and a fork of a
  project without checks of its own runs our gates on our own lines only
  (`templates/fork/own_gates.py`, `UPSTREAM_CHECKS=no`).
  Version 32 adds chapter 15, design and architecture: published
  interfaces are defined first and only extended in a compatible way,
  each module hides one design decision and can be tested alone, the core
  does not depend on input and output, the limits of pylint's design
  checker are never raised, load-bearing decisions get a decision record,
  and an existing, tested module is changed only after a discussion, with
  an agreed scope, unchanged existing tests and a review.
  Version 33 adds chapter 16, documentation in step with the code: a test
  in the gate `tests` compares names, configuration keys, links, images and
  PDFs with the code of the same commit, and an announced change must touch
  the documentation and say whether it holds a decision. Tests isolate the
  home directory.
  Version 34 adds the rule for gates that read a tool's report (log lines
  around it do no harm, an unreadable report fails and is shown), applied
  in the fork gates, and a note on CA certificates.
  Version 35 adds the rule for a tool that starts at login on a machine with
  an encrypted home folder: a machine-wide autostart entry whose `Exec=`
  names a program outside the home folder, with a template tested against
  the generator of systemd.
  All
  commands run as the normal user unless stated.
lang: en
toc: true
toc-depth: 2
numbersections: true
geometry: a4paper, margin=2.2cm
colorlinks: true
linkcolor: blue
urlcolor: blue
header-includes:
  - \usepackage[most]{tcolorbox}
  - \renewenvironment{Shaded}{\begin{tcolorbox}[colback=black!7,boxrule=0pt,arc=0pt,size=fbox,boxsep=5.85pt,left=1pt,right=1pt,unbreakable]}{\end{tcolorbox}}
  - \fvset{fontsize=\small}
  - \usepackage{float}
  - \floatplacement{figure}{H}
---

# How to use this handover

1. **In a new chat:** attach this file and say "apply the conventions of the
   handover". Claude must follow it as the project standard.
2. **For an existing project:** bring it in line at its next release with
   the migration checklist in Appendix C.
3. **Precedence:** this version replaces `dev-conventions-handover_v1_2026-11-20`,
   `dev-conventions-handover_v2_2026-11-21` and
   `directory-layout-rules_v2_2026-11-20`; all are fully contained here. It also replaces the older rule "own tools and their data live
   under `~/scripts` and `~/Projects`".
4. **Changes v34 to v35:** chapter 2 (rule 16: start at login with an
   encrypted home folder; table, rule 7), chapter 9 (one row), Appendix C
   (item 48), Appendix F (`templates/autostart.desktop` and its tests),
   sources 56 to 58, glossary. No file that projects copy byte for byte
   changed.
4. **Changes v33 to v34:** chapter 5 (a gate that reads a tool's report),
   chapter 9 (two rows), chapter 14 (reading the report of a tool, CA
   certificates, a checker that stopped), Appendix C (item 47), Appendix F
   (27 tests of the fork templates), source 55. Changed files:
   `templates/fork/check.sh`, `templates/fork/own_gates.py` and their
   tests; no file that projects copy byte for byte changed.
4. **Changes v32 to v33:** new chapter 16, documentation in step with the
   code (`tests/test_docs_current.py`, `tools/build_docs.sh`), chapter 4
   (two comments in the changelog), chapter 5 (tests isolate `HOME`),
   chapter 9 (three rows), chapter 10 (`docs` and `decision` in
   `patch.info`, one rule for Claude), Appendix C (item 46), Appendix F
   (the new templates), glossary; first decision record of the bundle. No
   script or test that projects copy byte for byte changed.
4. **Changes v31 to v32:** new chapter 15, design and architecture
   (published interfaces, module boundaries, dependency direction,
   testability by design, interface first, design metrics, architecture
   decisions, changes to existing tested modules), chapter 9 (one row),
   chapter 10 (one rule for Claude), Appendix C (item 45), sources 51 to
   54, glossary. No script, template or test changed.
4. **Changes v30 to v31:** chapter 14 (the wording rule is checked on our
   added lines and commit messages by the fork's privacy scan; a project
   without checks of its own: `UPSTREAM_CHECKS=no` in `check.sh`, our gates
   on our own lines with `own_gates.py`, tests from `TESTS` or skipped with
   the reason), Appendix C (item 44), Appendix F (the fork templates and
   their tests).
4. **Changes v28 to v29:** chapter 5 (one shared deny, allow and source
   list under `~/.config/dev-conventions/privacy/` that every project's
   privacy scan reads in addition to its own; answers `REVIEW` and `SIGN`),
   chapter 7 (review in Beyond Compare before the merge, off by default;
   signed release tags), chapter 8 (review inside `release.sh`), chapter 9
   (two rows), chapter 10 (wording rule: two ambiguous words never bare;
   the handover Markdown and PDF without version in their names, both in
   the repository, the PDF checked against the Markdown; the order tag ->
   artifact -> skill), chapter 11 (the new answers), Appendix C (item 43),
   Appendix F (new tests), glossary. From this version on the handover is
   `docs/dev-conventions-handover.md` and its PDF
   `docs/dev-conventions-handover.pdf`; the version stands in the document
   and in the tag. This version replaces
   `dev-conventions-handover_v28_2026-12-12`; the PDF of v26 left the
   repository (it stays in the history).
4. **Changes v27 to v28:** chapter 2 (rule 14: secrets in the keyring;
   rule 15: third-party upstream tools - both stood since December only in
   the account skill), chapter 6 (installation pattern: the bundle file
   `templates/install.sh`), chapter 7 (no install question without
   `./install.sh`), chapter 9 (four rows), chapter 10 (rules for Claude:
   command blocks with separators, commands that start from the state a
   stopped run left, `git branch -D` only after switching away and with the
   tip printed; the bundle-sync rule), chapter 11 (a finished CI job gets a
   last progress line), chapter 12 (`--resume` and `--abandon` after a
   stopped release), chapter 13 (second reference: the safe restart of a
   download tool), Appendix C (item 42), Appendix F
   (`templates/install.sh`, `manifests/install-body.sha256`, new tests),
   glossary. Merge commits stay as decided in v24 (chapter 3). This version
   replaces `dev-conventions-handover_v27_2026-11-30`.
4. **Changes v26 to v27:** chapter 5 (the bundle checks itself:
   `scripts/check.sh` runs the seven gates - privacy, shell, format, lint,
   types, security, tests - with `.venv` from the extra `dev` of a new
   `pyproject.toml`, `TEST_WORKERS`, `--dist load` and the check cache;
   `tests/conftest.py` loads the progress bar; term sources of the privacy
   gate in `~/.config/dev-conventions/privacy/sources.txt`; the tests of the
   check template no longer inherit `CHECK_FULL` from the calling run),
   Lessons learnt
   (two rows), Appendix C (item 41), Appendix F
   (`examples/privacy/sources.sample.txt`), source 48, glossary. This
   version replaces `dev-conventions-handover_v26_2026-11-30`.
4. **Changes v25 to v26:** the bundle is public (`peddanet/dev-conventions`;
   the earlier history stays private in `dev-conventions-history`);
   texts without private names, hosts and folders; Appendices D and E
   moved to their project; chapter 2 (rule 13: showcase in the README;
   rule 12 unchanged), chapter 10 (where the bundle is kept), Appendix C
   (item 40), Appendix F (`templates/showcase.tape`), sources 46 and 47,
   glossary; the repository has its own gates (`scripts/check.sh`:
   privacy, shell, tests) and a pre-push hook. That version replaced
   `dev-conventions-handover_v25_2026-11-30`.
4. **Changes v24 to v25:** chapter 12 (after a run without error, stale
   downloads and old apply scripts move to the releases folder with
   `mv --backup=numbered` instead of being deleted; an archive with only
   `blob=` lines counts as applied before when every "after" hash is on
   `origin/<base>`; `LC_ALL=C` for the report of `mv`;
   `reference/mediatools-apply-release.sh`), Appendix C (item 39),
   Appendix F. The PDF of that version was built
   (`docs/dev-conventions-handover_v25_2026-11-30.pdf`). That version
   replaced `dev-conventions-handover_v24_2026-11-30`.
4. **Changes v23 to v24:** chapter 2 rule 12 (work in units: list with a
   heading, `<Unit> n/N` before the progress, one result line per unit,
   counts per outcome at the end, the cause from the helper program;
   `templates/output-demo.sh --units`), chapter 3 (integration per
   transition, one owner per feature branch, keeping it current by
   rebase, foxtrot merges, review only into `develop`), chapter 9 (five
   rows), chapter 10 (size limits of `find` in bytes), chapter 11 (GitHub
   settings: linear history off, merge commits only, branches up to date),
   chapter 12 (archives applied before, `mv --backup=numbered`,
   `reference/mediatools-apply-release.sh`), Appendix C (item 38),
   Appendix F, sources 38 to 45, glossary. That version replaced
   `dev-conventions-handover_v23_2026-11-28`.
4. **Changes since v19:** chapter 11 (`gh pr checks <PR> --required`:
   only the required checks count; when develop holds nothing new,
   `merge/vX.Y.Z` is the tagged commit, and its finished tag run - release
   check, skipped gates - made v19 merge before the checks of the pull
   request had started; GitHub refused five times), a running job without
   steps yet shows "starting", 37 tests of the GitHub variant, Lessons
   learnt (new row), Appendix C (item 33). This version replaces
   `dev-conventions-handover_v19_2026-11-26`.
4. **Changes v18 to v19:** chapter 2 rule 12 and chapter 11 (the GitHub
   `release.sh` reads `gh pr checks <PR>` without `--json`, shows every
   answer of gh while it waits for the registration and a line every
   `RELEASE_HEARTBEAT` seconds, default 30; while a check runs one
   progress line per job when its step changes - bar, done/total steps,
   running step, seconds since the job started - repeated every
   `RELEASE_HEARTBEAT` seconds; the same for the CI run of a tag), the
   release tests set `NO_COLOR=1` (they failed in CI with `FORCE_COLOR=1`),
   36 tests of the GitHub variant, Lessons learnt (two rows), Appendix C
   (item 32), Appendix F. That version replaced
   `dev-conventions-handover_v18_2026-11-25`.
4. **Changes v17 to v18:** the compiled Python files
   (`templates/__pycache__/`, `tests/__pycache__/`, eight `.pyc`) that
   v17 carried by mistake are removed; a `.gitignore` keeps
   `__pycache__/`, `*.pyc` and `.pytest_cache/` out; Lessons learnt (new
   row). That version replaced `dev-conventions-handover_v17_2026-11-25`.
4. **Changes v16 to v17:** chapter 2 rule 12 (`templates/ci.yml` gates
   each tree once: job `gates (<python>)` on pull requests into `main` and
   `develop` only, job `release-check` alone on a tag, no run on branch
   pushes, `workflow_dispatch` for a branch by hand, pip cache; one step
   per gate as before), Lessons learnt (new row), Appendix C (item 31),
   Appendix F (9 tests of the check template). That version replaced
   `dev-conventions-handover_v16_2026-11-25`.
4. **Changes v15 to v16:** chapter 2 rule 12 (the library lives in
   `tools/output.sh` of the bundle, next to the scripts that need it;
   `release.sh` (both variants), `same-code.sh` and `review.sh` source it,
   colour the stop messages and end with a result block `DONE`/`FAILED`),
   chapter 11 (the release check of a tag is watched like the checks of a
   pull request: one line per change, heartbeat, failed log; 32 tests),
   Appendix C (item 30), Appendix F. That version replaced
   `dev-conventions-handover_v15_2026-11-25`.
4. **Changes v14 to v15:** chapter 2 rule 12 (the look reaches the
   scripts: `templates/check.sh`, `templates/pytest_progress.py`,
   `templates/ci.yml`; a missing `tools/output.sh` stops a script with
   exit 2), chapter 11 (the GitHub `release.sh` sources `tools/output.sh`
   and watches the checks itself: one line per change, heartbeat every
   2 min, failed log of a red check; 31 tests), Appendix C (item 29),
   Appendix F (new templates and tests). That version replaced
   `dev-conventions-handover_v14_2026-11-25`.
4. **Changes v13 to v14:** chapter 2 rule 12 (shared output library
   `templates/output.sh`, copied as `tools/output.sh`; the demo sources
   it), chapter 10 (where the bundle is kept: repository, tag, tarball,
   artifact), Appendix C (item 28), Appendix F (`templates/output.sh`).
   That version replaced `dev-conventions-handover_v13_2026-11-25`.
5. **Changes v12 to v13:** chapter 2 (rule 12: console output looks
   like `templates/output-demo.sh`; colour rules; plain log files),
   Appendix C (item 27), Appendix F (`templates/output-demo.sh`,
   `tests/test_output_demo.py`). That version replaced
   `dev-conventions-handover_v12_2026-11-25`.
6. **Changes v11 to v12:** chapter 11 (`gh pr create` and `gh pr merge`
   are retried five times, `RELEASE_RETRY_PAUSE` apart; the script stops
   without a pull request number; 28 tests), chapter 5 and Appendix F
   (`templates/check-cache.sh` works without `.git`; every child process
   in the bundled tests has a time limit of 300 s), chapter 9 (one
   lesson), Appendix C (item 26). Ported from the patch
   `dev-conventions-feature-release-robustness` of the mediatools chat,
   which was built on v8. That version replaced
   `dev-conventions-handover_v11_2026-11-25`.
7. **Changes v10 to v11:** chapter 5 (line length 120 for pycodestyle
   and pylint, both set explicitly), Appendix C (item 25). That version
   replaced `dev-conventions-handover_v10_2026-11-25`.
8. **Changes v9 to v10:** chapter 2 (rule 11: everything in English);
   chapters 6, 7 and 11 and Appendices A and B (all dialogs and messages
   of `release.sh` and `same-code.sh` in English, questions end in
   `[y/N]`, `j` is still accepted; `same-code.sh` prints
   `Bit-identical: YES` / `NO`); chapter 8 (`tools/review.sh` replaces
   `git difftool --dir-diff`); chapter 9 (two lessons); chapter 10 (rule:
   English); Appendix C (items 23, 24); Appendix F (`tools/review.sh`,
   `tests/test_review.py`). That version replaced
   `dev-conventions-handover_v9_2026-11-24`.
9. **Changes v8 to v9:** chapter 11 (the GitHub `release.sh` polls for
   the registration of the checks, `RELEASE_WAIT` is now the upper limit
   of that wait, default 600 s, new `RELEASE_POLL`; time measurement of
   every step), chapter 9 (one lesson), Appendix C (item 22), Appendix F
   (23 tests). That version replaced
   `dev-conventions-handover_v8_2026-11-24`.
10. **Changes v7 to v8:** chapter 3 (git identity), chapter 5 (privacy
   gate without terms, identities; tests isolated and bounded), chapter 11
   (at most three tags per push), chapter 9 (six lessons), chapter 10
   (form of instructions, user data, output as attachment), Appendix C
   (items 18 to 21). That version replaced
   `dev-conventions-handover_v7_2026-11-24`.
11. **Changes v6 to v7:** chapter 2 (rule 10: repository completeness),
   chapter 5 (each tree is checked in full once), chapter 9 (two lessons),
   chapter 10 (rule for Claude), Appendix C (items 16, 17), Appendix F
   (`templates/check-cache.sh`). This version
   replaces `dev-conventions-handover_v6_2026-11-21`.
12. **Changes v5 to v6:** chapter 5 (gate `shell` with shellcheck, CI
   installs it; `check.sh` activates the development venv; no
   `source .venv/bin/activate` in instructions any more), chapters 7 and
   10 (examples without `source`), chapter 9 (one lesson), chapters 11 and
   12 (GitHub `release.sh` and update script built and shipped),
   Appendix C (items 14, 15), Appendix F (new files). This version
   replaces `dev-conventions-handover_v5_2026-11-21`.
13. **Changes v4 to v5:** chapter 2 (row and rule 9: no loose files in the
   home directory; downloads to `~/Downloads`, temporary work under
   `/tmp`), chapter 9 (one lesson), chapter 10 (source hand-over writes to
   `~/Downloads`; rule for Claude), source 25.
14. **Changes v3 to v4:** chapter 4 (who decides the version part),
   chapter 9 (two lessons), chapter 10 (patch archive and rules for
   Claude), chapter 11 (Forgejo and GitHub, new), chapter 12 (`<tool>
   update`, new), chapter 13 (live update of a running process, new),
   Appendix C (migration items), Appendix F (template files, new).
15. **Changes v1 to v3:** chapter 3 (branching), chapter 6 (installation is
   offered by the release script), chapter 7 (release process), chapter 8
   (review with Beyond Compare), chapter 9 (lessons learnt), chapter 10
   (file-level verification, loud guards), Appendix A (generic
   `release.sh`), Appendix E (exclusion list).

# Directory layout (XDG)

Own tools follow the XDG Base Directory Specification. Each category has its
own base directory, the **tool name comes directly below it**, the tool's
own sub-folders below that:

~~~text
<base directory>/<tool>/<sub-folders>
~~~

| Purpose | Path | XDG variable (default) |
|------|------------|-------|
| Source code (git checkout) | `~/Projects/<tool>/` | - |
| Installed program (venv of a release) | `~/.local/share/<tool>/venv/` | `XDG_DATA_HOME` (`~/.local/share`) |
| Command for the shell | `~/.local/bin/<tool>` (link into the venv) | - (spec names `~/.local/bin`) |
| Configuration (no secrets) | `~/.config/<tool>/<tool>.ini` | `XDG_CONFIG_HOME` (`~/.config`) |
| Secrets (tokens, cookies, passwords) | desktop keyring (Secret Service, rule 14); fallback `~/.config/<tool>/secrets.ini`, mode 600 | - |
| Privacy lists of the privacy gate | `~/.config/<tool>/privacy/denylist.txt`, `allowlist.txt` | `XDG_CONFIG_HOME` |
| State: databases, logs, run history | `~/.local/state/<tool>/` | `XDG_STATE_HOME` (`~/.local/state`) |
| Cache: re-creatable data (thumbnails ...) | `~/.cache/<tool>/` | `XDG_CACHE_HOME` (`~/.cache`) |
| Menu entry and icon of a GUI (`<data>` = `~/.local/share`) | `<data>/applications/<tool>.desktop`, `<data>/icons/hicolor/scalable/apps/<tool>.svg` | `XDG_DATA_HOME` |
| Start at login (only if the tool needs it) | `/etc/xdg/autostart/<tool>.desktop` (root, mode 0644; rule 16) | - |
| Small standalone scripts **not** under version control | `~/scripts/` | - |
| Downloads, delivered archives and patches, hand-over archives for Claude | `~/Downloads/` | - (`XDG_DOWNLOAD_DIR`) |
| Temporary work files | `mktemp -d` (a new folder under `/tmp`) | `TMPDIR` (default `/tmp`) |
| User payload (videos, downloads ...) | wherever the user chooses; path stored in the configuration | - |

Rules:

1. **Order:** category first, then the tool: `~/.local/state/<tool>/`, not
   `~/.local/<tool>/state/`.
2. **Environment wins:** code reads the `XDG_*_HOME` variables; an unset,
   empty or relative value falls back to the default.
3. **Everything under version control is installed** (never run from
   `~/scripts`); `~/scripts` keeps only small unversioned scripts.
4. **Cache must be expendable:** the tool works if `~/.cache/<tool>/` is
   deleted and rebuilds what it needs.
5. **Secrets** in the desktop keyring (rule 14, since v28), never in the
   repository, a data or archive folder or `<tool>.ini`; only without a
   keyring backend in `~/.config/<tool>/secrets.ini`, mode 600.
6. **`~/.local/bin` in `PATH`:** Ubuntu's `~/.profile` adds it only if the
   directory exists at login; a new `~/.local/bin` needs one logout/login.
7. **Backup / new machine:** copy `~/Projects/`, `~/.config/<tool>/`,
   `~/.local/share/<tool>/` (without `venv/`), `~/.local/state/<tool>/` and
   `~/scripts/`; skip `~/.cache/`. Rebuild venvs with `install.sh`, because
   a venv is bound to the Python version of the machine. A tool that starts
   at login also has `/etc/xdg/autostart/<tool>.desktop` outside the home
   folder (rule 16).
8. **Moving old files:** a new version moves files of an old layout on its
   first start, never overwrites an existing target, reports every move
   and removes folders that became empty.
9. **Nothing loose in the home directory.** No command, script or
   instruction writes files directly into `~` (for example
   `-o ~/<tool>-src.tar.gz`). Everything downloaded, delivered or handed
   over goes to `~/Downloads/` (spelled with capital D); `~/Downloads` is
   the working directory for such files. Temporary work goes into a new
   folder from `mktemp -d`, which lies under `/tmp`: on Ubuntu 24.04
   `/usr/lib/tmpfiles.d/tmp.conf` contains `D /tmp 1777 root root 30d`, so
   systemd-tmpfiles empties `/tmp` at boot and removes entries older than
   30 days (source 25; check on the own machine with
   `cat /usr/lib/tmpfiles.d/tmp.conf`). No tool and no instruction adds
   files or folders at the first level of `~`.
10. **The repository is complete.** A fresh copy (clone or unpacked
    archive) is enough to develop, test, release and install the tool.
    - Every file the program needs at run time is a real file in the
      repository, never only generated into `~/.local` or `~/.config` and
      never only a string in the code: icons
      (`src/<package>/data/<tool>.svg`, declared as package data in
      `pyproject.toml`), templates, helper scripts, desktop files. The code
      reads them from the package; installers copy them.
    - Only private data stays out: what the user creates while using or
      developing (deny and allow list, real configuration, snapshots,
      logs, secrets).
    - Every file that lives outside the clone has a sample in `examples/`
      with invented content (Lorem ipsum, `/home/USER`):
      `config.ini.sample` (identical to the built-in template), other
      `*.ini.sample`, `privacy/denylist.sample.txt`,
      `privacy/allowlist.sample.txt`, demo data. A test keeps each sample
      in step with the code (template equality, the parser accepts it,
      the lists hold terms).
    - Images come with their source: screenshots made from demo data; the
      social preview of GitHub as `docs/images/social-preview.png`
      (PNG, GIF or JPG under 1 MB, 1280 x 640 pixels) next to its source
      `social-preview.svg`.
    - `CONTRIBUTING.md` has a table "local files of a developer": path on
      the machine, who writes it, sample in the repository, what it is
      needed for; the copy command for the privacy lists (`cp --update=none` from the
      samples, `chmod 600`); and a link to the explained folder layout
      (`~/.config`, `~/.local/state`, `~/.local/share`, `~/.cache`) in the
      user guide.
11. **Everything in English.** Every project is written in English
    only: dialogs, questions, messages and log lines of every program and
    script, documentation, commit messages, comments, names of variables,
    functions and files, test data. Yes/no questions end in `[y/N]`;
    `j` is still accepted as an answer so that old habits do not break.
    The conversation with Claude may be German; nothing German goes into
    a repository.
12. **One look for the console output.** Every program and script of a
    project - `check.sh`, `release.sh`, the update command, the tool
    itself where it reports steps - prints like the format template
    `templates/output-demo.sh` (run it with `bash`, `--fail` for a
    failing gate, `NO_COLOR=1` for the log view). Binding is the look:
    - block titles: cyan, `══ <title> ══…`, all of one width;
    - stages: `▶ [n/7] <name>  <tool and arguments, short>`;
    - one result line per stage: green `✔ PASS`, red `✘ FAIL`, yellow
      `– SKIP`, then one fact, the duration on the right;
    - details dim, notes yellow with `!`;
    - tests: a progress bar with percent, count, elapsed time and the
      slow module, at the end the slowest tests;
    - while CI runs: one line per change of a job, one progress line per
      job when its step changes (bar of the finished steps, done/total,
      running step, seconds since the job started), repeated every
      `RELEASE_HEARTBEAT` seconds (default 30) while nothing changes;
      while GitHub has not registered the checks yet, every answer of gh
      and a line every `RELEASE_HEARTBEAT` seconds - never a silent wait;
    - at the end the time measurement and a result block (`DONE` green,
      `FAILED` red, with what is unchanged and the undo command).

    Colours: never when `NO_COLOR` is set (it wins over `FORCE_COLOR`);
    otherwise when `FORCE_COLOR` is set or standard output is a terminal.
    Log files are plain text without colour codes. The template only
    prints; its names and numbers are invented. The functions behind the
    look are the shared library `tools/output.sh` (`title`, `stage`,
    `pass`, `fail`, `skip`, `info`, `detail`, `note`, `bar`, `ci`,
    `timing`; until bundle v15 `templates/output.sh`); a project copies
    it as `tools/output.sh` and its scripts
    source it, so the look is the same everywhere; a script whose
    `tools/output.sh` is missing stops with exit 2 and names the file.
    Since bundle v15 the look reaches the scripts: `templates/check.sh`
    (gates as numbered stages, one result line each, `--fast`,
    `--only <gate>`, result block), `templates/pytest_progress.py`
    (progress bar instead of pytest's dots, the five slowest tests;
    loaded from `tests/conftest.py`, `PYTEST_PROGRESS=0` switches it
    off), `templates/ci.yml` (job `gates (<python>)`, one step
    `gate: <name>` per gate; since v17 the gates run on pull requests
    only and a tag gets the short release check, so each tree is gated
    once in CI) and the watcher in the GitHub
    `release.sh`. Since v16 both `release.sh` variants, `same-code.sh`
    and `review.sh` print in the look: stops as red `✘ <script>: ...` on
    standard error, steps as titles and PASS lines, hints as `!` notes,
    and at every end after the start a block `Result` with `DONE` (what
    was done) or `FAILED` (the message above names what is unchanged and
    the undo command). Still open: the update command of the projects.

    **Work in units (since v24).** A program or script that works on a
    list of units (files, downloads, archives, ...) shows where it is at
    every moment (`bash templates/output-demo.sh --units`):
    1. it announces the list before working on it, with a heading that
       says what happens to it, e.g. `Analysing 5 file(s) with <model> on
       <machine>`, followed by the numbered items;
    2. it names each unit *before* its progress, with its number and the
       total, e.g. `File 2/5  <name>`; progress lines of that unit stand
       below it. A bare `sending file` that does not say which file is not
       allowed;
    3. it ends each unit with one result line: outcome, the essential fact,
       duration (`done: <title>`, `failed: <reason>`, `skipped, empty file
       (0 bytes)`);
    4. it ends the run with one result line: the counts per outcome and the
       total time, e.g. `Result: 3 done, 1 failed, 1 skipped - 15:40 total`,
       inside the result block of the run;
    5. an error message names the cause the tool received, not only its own
       summary - for a failing helper program its last lines of error
       output (example: "moov atom not found" behind "the video duration
       cannot be read").

13. **Show how the project is built (showcase, since v26).** A person who
    opens the repository - a recruiter, a reviewer, a future colleague -
    sees within one screen that the project is built with gates and a
    release process, not only what it does. Every project README has,
    directly below the introduction, a section `## How this project is
    built` with:
    1. the CI badge of the gates workflow (GitHub projects);
    2. a Mermaid diagram of the flow feature -> gates -> `develop` ->
       release -> tag; GitHub draws it from the text (source 46), so it
       stays in step with the conventions;
    3. a terminal recording of `tools/check.sh` (the seven gates, the
       progress bar) and, optionally, of `tools/release.sh`, as GIF in
       `docs/images/`, made with VHS from a recording script `<name>.tape`
       next to it (source 47; template `templates/showcase.tape`). The
       script is the source of the picture (rule 10): it is committed, the
       recording can be repeated with every release;
    4. a link to the public conventions: `https://github.com/peddanet/dev-conventions`.

    Recordings and screenshots show demo data only (`examples/`, Lorem
    ipsum), never a real folder, host or collection. The privacy scan of
    the project checks an image through its text source: it lists `.tape`
    next to `.svg` and `.mmd` as text sources (as `scripts/privacy_scan.py`
    of this bundle does), so the script is scanned exactly; an image
    without a source is read by text recognition. Nothing on the profile
    or in a public repository may hint at private content (rule 10).

14. **Secrets in the keyring (since v28; in the account skill since
    December 2026).** Every secret (API token, session cookie, bearer token,
    password) is stored with the Python package `keyring` (Secret Service
    backend: GNOME Keyring or KWallet, needs `secretstorage`):
    `keyring.set_password("<tool>", "<platform>:<account>", value)`, read
    with `get_password`, removed with `delete_password` only on explicit
    request of the user.
    * Commands: `<tool> secret set <platform>` reads the value from a hidden
      prompt or standard input, never from an argument (arguments land in
      the shell history and in `ps`); `<tool> secret check <platform>` says
      present or missing and, if possible, valid or expired, and never
      prints the value; `<tool> secret forget <platform>` asks `[y/N]`. The
      GUI offers the same (CLI/GUI parity).
    * Without a keyring backend (headless, SSH without session bus) the
      fallback is `~/.config/<tool>/secrets.ini`, mode 600, created with
      `os.open(..., 0o600)`; the tool prints a yellow `!` note that the
      secret lies unencrypted in that file. Never a silent fallback.
    * Migration: a new version finds an old secret (configuration file,
      archive folder), writes it into the keyring, reads it back to verify,
      then moves the old file with `LC_ALL=C mv -v --backup=numbered` into
      `~/.local/state/<tool>/migrated/` (nothing is deleted) and reports
      every step.
    * Logs, error messages, manifests and test output never contain a
      secret; tests use an in-memory keyring backend
      (`keyring.set_keyring(...)`), never the real one.
15. **Third-party upstream tools (since v28; in the account skill since
    December 2026).** A tool that drives an external program or library it
    does not own (gallery-dl, yt-dlp, an npm tool, ...) stays usable when the
    upstream project disappears or breaks. Reference implementation: a
    private download tool of the owner, 3.4.0 (`upstream.py`, `pins.py`, `mirror.py`,
    `toolsetup.py`).
    * **Pull mirror on the own Forgejo:** every upstream source repository
      is a pull mirror (`root/<upstream-name>`, private, interval 24 h),
      created once with `POST /api/v1/repos/migrate` (`"mirror": true`,
      `"service": "git"`). The mirror follows the place of active
      development (gallery-dl: Codeberg, not the GitHub copy).
    * **Prune off, explicitly:** Forgejo creates pull mirrors with prune on
      (`git fetch --tags --prune`), which deletes branches and tags that
      upstream deleted. Right after creating: `PATCH
      /api/v1/repos/<owner>/<repo>` with `{"enable_prune": false}`; the API
      does not report the value back, so check the box in Settings ->
      Mirror settings. Even with prune off a forced push upstream rewrites
      the mirror's branches; the kept packages are the real protection.
    * **Local working mirror** below `~/Projects/<upstream>-mirror`
      (`<upstream>.git`, `packages/`, `mirror.json`), fetched with `git
      fetch --no-prune --tags <source> +refs/*:refs/*` and
      `GIT_TERMINAL_PROMPT=0` (stored credentials only). Nothing is deleted.
    * **Sources with fallback:** own Forgejo mirror first, upstream second;
      settings for the base address of the own mirrors (credentials in the
      address are refused) and the mode `auto|internal|origin`; a one-off
      source per command (`--url`).
    * **Pinned version:** exactly one version per upstream in one place
      (`pins.py`), never "latest" automatically. Raising a pin is a normal
      release of the tool with its CHANGELOG entry, after a trial run.
    * **Installable packages kept:** after every installation from the
      registry the packages of the pinned version stay in `packages/`
      (Python: `pip download --only-binary=:all:` of the package and its
      dependencies; npm: the built `.tgz` plus the lock file of the tag).
      Install order when the registry fails: registry -> kept packages (no
      network) -> release tag of the local mirror, built from source. The
      setup command can force the mirror path (`setup --from-mirror`).
    * **Update notice, not update:** status, doctor and setup compare the
      pin with the newest release tag of the local mirror and show the
      changelog entries since the pin that concern the tool's platforms;
      entries that look like the fix of an error line of the own run logs
      of the last 90 days come first. A `notes` command lists everything;
      the status points out a local mirror older than 7 days. The user
      decides.
    * Documentation: the user guide explains the mirror setup (including
      prune off), the notice and how a pin is raised; the developer guide
      shows the chain registry -> kept packages -> Forgejo mirror ->
      upstream.
16. **Start at login (since v35).** A tool that must start at login installs
    a machine-wide autostart entry, `/etc/xdg/autostart/<tool>.desktop`
    (owner root, mode 0644). An entry that lies only in
    `~/.config/autostart` does not count as "starts at login".
    * **Why:** systemd turns autostart entries into user units
      (`app-<tool>@autostart.service`) with
      `systemd-xdg-autostart-generator`, which runs when the systemd user
      instance starts. On a machine with an encrypted home folder (fscrypt)
      the home can still be locked at that moment; the generator then finds
      no `~/.config/autostart` and says so only in its debug output
      (measured on Pop!_OS 24.04 with COSMIC, 2026-12-30: units only from
      `/etc/xdg/autostart`; source 56).
    * **`Exec=` starts a program outside the home folder.** The generator
      looks for the program of `Exec=` (and `TryExec=`) at the same moment
      and leaves the entry out when it does not exist. So
      `Exec=/home/USER/.local/bin/<tool>` fails in `/etc/xdg/autostart` too
      (tested with systemd 255.4: `not generating unit, executable specified
      in Exec= does not exist`). The entry therefore starts the shell, which
      looks into the home folder only when the unit starts, after the login:

      ~~~ini
      Exec=/bin/sh -c "exec ~/.local/bin/<tool> <arguments>"
      ~~~

      No `TryExec=`, no `Path=` into the home folder. Template
      `templates/autostart.desktop`, checked against the real generator by
      `tests/test_autostart_template.py`.
    * **Installing:** the entry is a file of the package
      (`src/<package>/data/autostart.desktop`, rule 10). `<tool> autostart`
      compares it with the installed file and, when they differ, prints the
      command; neither the tool nor `install.sh` ever calls `sudo`
      (`<tool> autostart` can stand in `POST_INSTALL` of `install.sh`,
      chapter 6). The command needs `sudo` because the folder belongs to
      root:

      ~~~bash
      sudo install -m 0644 <path of the entry> /etc/xdg/autostart/<tool>.desktop
      ~~~

      An older entry of the same name in `~/.config/autostart` moves to
      `~/.local/state/<tool>/migrated/`: as soon as the generator runs with
      the home unlocked (`systemctl --user daemon-reload`), it would win over
      the machine-wide one. The machine-wide entry applies to every user of
      the machine; for a user without the tool the unit fails, nothing else
      happens.
    * **Check after the next login, never assume.** systemd escapes a hyphen
      in the name (`demo-tool` becomes `app-demo\x2dtool@autostart.service`),
      so list all units instead of asking for one:

      ~~~bash
      systemctl --user list-units --all 'app-*@autostart.service'
      ~~~

    * **The file outside the home** stands in the table "local files of a
      developer" (rule 10) and in the backup list (rule 7).
    * **User units have the same problem:** a unit in
      `~/.config/systemd/user` is not seen either while the home is locked.
      A tool that needs one says so in its documentation and is checked after
      a login as well.
    * **Look at the machine first.** The guide of fscrypt wants
      `pam_fscrypt.so` before `pam_systemd.so` in the PAM session (source 57),
      and the packages of Ubuntu 24.04 ask for that order (priority 100
      before 0). A home that is still locked therefore points to a changed
      PAM configuration or to a user manager that starts at boot, long before
      the login (`loginctl enable-linger`, source 58). Both can be read
      without `sudo`: `loginctl show-user "$USER" -p Linger` and `grep -nE
      'fscrypt|systemd' /etc/pam.d/common-session`. Correcting the cause also
      brings back the user units; the rule stays as it is, because a tool
      cannot rely on the settings of a machine.

# Repository and branching (git-flow)

The model follows git-flow (Driessen) without release branches: the
release script does the work of a release branch in one step.

| Branch | Created from | Merged into | Purpose |
|---|---|---|---|
| `main` | - | - | releases only; every release is an annotated tag `vX.Y.Z` |
| `develop` | `main` | `main` | integration of finished features |
| `feature/<name>` | `develop` | `develop` (rebase + `--no-ff`) | one new function or change |
| `hotfix/<name>` | `main` | `main` + `develop` | urgent fix of the released version |

* **Collecting features:** several feature branches can be merged into
  `develop` before one release. While they wait, `develop` differs from
  `main`; after every release from `develop`, `main`, `develop` and the tag
  hold bit-identical code.
* **Feature integration:** the feature branch is rebased onto the current
  `develop` (its commits are re-applied after its newest commit, so the history stays
  linear and conflicts are solved on the feature branch), then merged with
  `--no-ff`, which always writes a merge commit: the feature remains
  visible as one unit in the history.
* **Hotfix from `main`:** a hotfix must not carry unreleased features of
  `develop`; it starts from `main` (`git switch -c hotfix/<name> main`).
* **No manual commits** on `main` or `develop`; they change only through
  `tools/release.sh`.
* The pre-push hook (`.githooks/pre-push`, activated once per clone with
  `git config core.hooksPath .githooks`) runs all quality gates before
  anything leaves the machine. It is never bypassed with `--no-verify`.

**How each transition is integrated (since v24).** The default is rebase
plus a merge commit; a fast-forward is allowed only where it moves a branch
up to a state that already contains it:

| Transition | Method | Who |
|---|---|---|
| `feature/<name>` -> `develop` | the owner rebases onto `develop`, then a merge commit (`--no-ff`); with other contributors: pull request, review by the owner of the repository | contributor, integrator |
| `develop` -> `main` (release) | merge commit (`--no-ff`) with the subject `<tool> X.Y.Z: <message>`, tag on it | `tools/release.sh` (integrator only) |
| `main` -> `develop` after a release | fast-forward | `tools/release.sh` |
| `hotfix/<name>` -> `main` | merge commit (`--no-ff`) | `tools/release.sh` |
| `main` -> `develop` after a hotfix | fast-forward if `develop` holds nothing new, else a merge commit | `tools/release.sh` |

With the merge commit the first-parent line of a branch
(`git log --first-parent`) shows one entry per feature or release; the
rebase before it keeps that line straight.

**Feature branches (since v24).**

* **One owner per feature branch.** A rebase rewrites the branch; two
  people working on one feature branch would pull the ground from under
  each other.
* **The owner keeps it current by rebase, never by merge:**
  `git fetch origin && git rebase origin/develop` while working and once
  more before the pull request. `develop` is never merged into a feature
  branch, also not with GitHub's button "Update branch" - only "Update
  with rebase" (source 40).
* After a rebase the owner pushes **his own feature branch** with
  `git push --force-with-lease`: it overwrites the branch on the server
  only if nobody else changed it meanwhile (source 41). A forced push to
  `main` or `develop` never happens (protection rule, chapter 11).
* A pull request whose `develop` moved meanwhile is not merged; GitHub
  blocks it ("Require branches to be up to date", chapter 11). The owner
  rebases again and pushes; the same pull request is updated and its
  checks run again - no new pull request.
* Reviews belong to pull requests into `develop`. A pull request author
  cannot approve his own pull request (source 42), so a required review
  of the owner's own `develop` -> `main` release protects against nobody;
  `main` changes only through `tools/release.sh`.

**Foxtrot merges are forbidden.** A merge commit whose first parent is a
local commit and whose second parent is the previous state of
`origin/develop` (or `origin/main`) is a foxtrot merge (source 38). It
arises from a commit made directly on `develop`, a push refused because the
server moved, a `git pull` that merges, and a second push. No work is lost,
but the first-parent line of `develop` now runs through the local commit:
the features merged on the server meanwhile drop out of it, and
`git log --first-parent`, `git revert -m 1` and `git bisect --first-parent`
see a different history than the one that happened. The rules above
prevent it: no commits by hand on `main` or `develop`; `git pull
--ff-only` on both, which stops instead of merging; `tools/release.sh`
starts from the state of `origin` and publishes nothing when `origin`
moved. Whoever still has an unpublished own commit on `develop` and a
refused push uses `git pull --rebase`, never a merging `git pull`.

# Version number and changelog

* **One source:** the version lives only in `src/<package>/__init__.py`
  (`__version__ = "X.Y.Z"`); `pyproject.toml` reads it with
  `version = { attr = "<package>.__version__" }`. No `VERSION` file.
* **Never edited by hand:** `tools/release.sh` computes the new version
  from the newest tag on `main` and the requested part and writes it.
* **Semantic Versioning:** patch = bug fix (1.1.3 -> 1.1.4), minor = new
  function (-> 1.2.0), major = incompatible change (-> 2.0.0). A change of
  developer tools only (scripts, tests) is a patch.
* **The effect decides, not the place of the change:**

  | Part | The change ... | Examples |
  |---|---|---|
  | `patch` | corrects behaviour that was wrong; no new option, no new command | a method computes a wrong value; a crash; a wrong message; only tests, scripts, documentation |
  | `minor` | adds something the user can use; everything that worked before works unchanged | new command, new option, new column in a report, new GUI element |
  | `major` | makes something that worked before stop working or behave differently | option removed or renamed, file format the old release cannot read, changed default that changes results |

  A change touching several rows takes the highest one. "Hotfix" is not a
  part but a branch type (from `main`, always a patch).
* **Who decides the part:**
  1. **Patches from Claude:** Claude decides the part by this table and
     writes it together with the release message into the patch archive
     (`patch.info`, chapter 10). `<tool> update` and `tools/release.sh`
     do not ask for it again.
  2. **Feature or hotfix for Claude's patches:** Claude decides as well. An
     urgent fix while `develop` holds unreleased features is a hotfix from
     `main`; everything else is a feature from `develop`.
  3. **Own changes of the user:** `tools/release.sh` asks (empty answer =
     minor); the table above is the guide.
* **CHANGELOG.md:** every change adds lines under `## [Unreleased]`, sorted
  under `### Added`, `### Changed` or `### Fixed`, each line starting with
  `- `; the release script turns this into `## [X.Y.Z] - <date>`. Only
  version headings use level 2 (`## [`); the release script recognises
  sections by `## [`. Since v33 a change with lines under `### Added` or
  `### Changed` also changes the documentation and names its decision, or
  says in a comment why not (chapter 16).

# Quality gates

One script for local runs, the pre-push hook and CI: `tools/check.sh`
(`--fast` skips the tests while editing).

| Gate | Tool | Pass criterion |
|---|---|---|
| privacy | `tools/privacy_scan.py` | no local secret or folder name in files, paths, commit messages |
| shell | shellcheck | no finding in any shell script (`install.sh`, `tools/*.sh`, hooks, bundled scripts) |
| format | pycodestyle | no finding, line length 120 |
| lint | pylint | 10.00/10 incl. Google-style docstrings, line length 120 |
| types | mypy | no error |
| security | bandit | no finding |
| tests | pytest + coverage | all pass, branch coverage >= 90 % |

**Line length 120.** Both tools need it set explicitly, because their
defaults differ: pycodestyle allows 79 characters (source 26), pylint
100 (`pylint --generate-toml-config`, pylint 4.1.4: `max-line-length =
100`). pycodestyle reads its project options only from `setup.cfg` or
`tox.ini`, not from `pyproject.toml` (source 26), so `check.sh` passes
the value on the command line; pylint takes it from `pyproject.toml`:

~~~text
tools/check.sh:   pycodestyle --max-line-length=120 src tests tools examples
pyproject.toml:   [tool.pylint.format]
                  max-line-length = 120
~~~

**shellcheck** (source 18) is a static analyser for shell scripts: it
finds quoting errors, unset variables, wrong tests and similar mistakes
before a script runs. It is a gate since v6, so it runs locally, in the
pre-push hook and in CI, not only before a delivery:

~~~bash
gate shell    shellcheck install.sh tools/*.sh .githooks/pre-push
~~~

`check.sh` stops with an installation hint when it is missing (Ubuntu
package `shellcheck`; `sudo apt install shellcheck`, because apt writes to
`/usr`). The CI job installs it with the other system tools
(`sudo apt-get install -y ... shellcheck` in the workflow; on Forgejo in
the runner image or job). A justified exception is written next to the
line, never globally: `# shellcheck disable=SC1091  # <reason>`.

**A gate must never pass silently because its input is missing.** Example:
after moving the configuration, the privacy scan found no terms and was
skipped during a push; it now refuses to run while an old configuration
still exists. Generally: **without any local term the privacy scan fails**
(exit 2) instead of passing; only in CI (`CI=true`, always set by GitHub
Actions) it is skipped and says so, because CI has no local list by
design. Claude's sandbox has no deny list either; there the gate must fail
until a placeholder list is created, so a green sandbox run never claims a
privacy check that did not happen.

**A gate that reads a tool's report (since v34).** Some gates do not only
take the exit code of a tool but read its output (JSON, or lines
`path:line: message`). For every such gate, in every language:

- log lines before or after the report do no harm: the gate looks for the
  report, it does not expect the output to hold nothing else;
- without a complete report the gate fails, it never counts "nothing
  found"; the exit codes that mean "checked" are listed per tool;
- on failure it shows the first lines of what the tool printed, on standard
  output and standard error, instead of an error of the reading program.

The gates of the table above use the exit code alone and need none of this.
The two places in the bundle that read a report are the fork gates:
`json_report` in `templates/fork/check.sh` and `own_gates.py` (chapter 14).

**The privacy scan also checks the identities.** Author and committer of
every commit and tagger of every tag are searched for the terms, and every
e-mail address must be a no-reply address (`*@users.noreply.github.com`,
`noreply@github.com`, `noreply@anthropic.com`) or stand on its own line in
the allow list. Reason: commits made with the global git identity put a
real name and a private address into a public history (session-snap
before 2.0.0, rewritten with a history rewrite). Reference implementation:
`tools/privacy_scan.py` of session-snap 2.1.3.

**Terms a tool derives itself (since v27).** A tool's own privacy scan can
take terms that stand in no list file - a media tool, for example, takes
the names of the folders directly below its library folder. The scan of the
public bundle reads every `~/.config/<tool>/privacy/` list, but it cannot
know such derived terms; in v26 it therefore published without them (a
later check with those names found nothing). Since v27
`scripts/privacy_scan.py` of the bundle also reads the private file
`~/.config/dev-conventions/privacy/sources.txt`, one source per line:

~~~text
folders ~/<place> except <name>,<name>   the folder names directly below are terms
list ~/<place>/<file>.txt                one more term file in deny-list format
~~~

The file names the places, the code knows only the two kinds, so nothing
private enters the public repository; the scan reports each source by line,
kind and number of terms, never by its path. A source that cannot be read
(a disk not mounted, a moved file, an unknown kind) fails the scan with exit
2, by the rule above. Terms that a tool takes from its configuration (an
account name, an output folder) are entered once by hand in the bundle's
deny list. A tool whose lists do not live in `~/.config/<tool>/privacy/`
yet is brought there at its next release (Appendix C, item 5); until then a
`list` source covers it. Sample: `examples/privacy/sources.sample.txt`.

**One shared list for all projects (since v29).** Terms and allowed
phrases that concern every project are kept once, in
`~/.config/dev-conventions/privacy/` (`denylist.txt`, `allowlist.txt`,
`sources.txt`), instead of being repeated in each tool's own lists, where
they drift apart. Every project's privacy scan reads these three files in
addition to its own `~/.config/<tool>/privacy/` lists: its terms are the
union of both deny lists and the term sources, its allowed phrases the
union of both allow lists. A project list never removes a shared term.
The shared files are private, like every list (`chmod 600`), and never
enter a repository. The bundle's own scan has always read them; a project
scan adopts them at its next release (Appendix C, item 43). An allowed
phrase is never a single ambiguous word on its own (chapter 10, wording
rule): it would hide the word in every context.

**Tests never touch the real desktop or session.** Tests that start
programs or talk to the compositor set their own environment
(`WAYLAND_DISPLAY` to a name that does not exist, `XDG_RUNTIME_DIR` to a
temporary folder, the tool's own data folders to a temporary folder) and
work only on dummy processes the test started itself. Every wait for a
child process has a time limit; on timeout the test kills the child and
fails with what it last printed (session-snap: `Base.wait_child`). An
unbounded `os.waitpid(pid, 0)` once blocked a whole gate run for minutes
without a reason.

**Tests isolate the home directory (since v33).** No test reads or writes
the real home directory, and never a real browser profile: what the test
finds there differs per machine, is private, and may be in use. `HOME`,
`XDG_CONFIG_HOME`, `XDG_STATE_HOME`, `XDG_DATA_HOME`, `XDG_CACHE_HOME` and
`XDG_RUNTIME_DIR` point into the temporary folder of the test before the
program under test is imported or started, for every test and not only for
those known to need it; profiles are invented files the test wrote. The
first archive of session-snap 2.4.0 read the owner's real browser profile
and was stopped only by the owner's own gate, because Claude's sandbox has
no such profile. The fixture for `tests/conftest.py`:

~~~python
@pytest.fixture(autouse=True)
def isolated_home(tmp_path_factory, monkeypatch):
    """Point HOME and the XDG folders into a temporary folder."""
    home = tmp_path_factory.mktemp("home")
    monkeypatch.setenv("HOME", str(home))
    for name in ("CONFIG_HOME", "STATE_HOME", "DATA_HOME", "CACHE_HOME", "RUNTIME_DIR"):
        monkeypatch.setenv(f"XDG_{name}", str(home / name.lower()))
~~~

A module that reads these variables when it is imported needs them set
before the import, in `tests/conftest.py` itself.

The development tools come from the extra `dev`, installed once into the
development venv `.venv` of the project (`.venv/` is in `.gitignore`):

~~~bash
cd ~/Projects/<tool> && python3 -m venv .venv && .venv/bin/pip install -e '.[dev]' && \
    git config core.hooksPath .githooks
~~~

**`check.sh` activates the venv itself.** An active venv is used as it is;
otherwise the script activates `.venv` of the project for its own run.
The activation ends with the script, the calling terminal stays as it was
(no `deactivate` needed), and the pre-push hook, `tools/release.sh` and
the update command profit without further steps. CI has no `.venv` and
installs the tools directly. Nothing is created or installed by the
script; a missing tool stops it with the command to create the venv.
The block, placed after `cd` to the project root (template
`templates/check-venv.sh`, Appendix F):

~~~bash
if [[ -z "${VIRTUAL_ENV:-}" && -f .venv/bin/activate ]]; then
    # shellcheck disable=SC1091  # path chosen at run time
    source .venv/bin/activate
    echo "venv: .venv (activated for this check)"
fi
~~~

Instructions therefore no longer start with `source .venv/bin/activate`;
to call the tool from the clone by hand, activate it in that terminal.

**Each tree is checked in full once.** `tools/release.sh` and the pre-push
hook call `check.sh` several times for the same code: one release of
session-snap 2.1.1 ran all gates five times (about two minutes each) for
only two different trees, feature and release. `check.sh` therefore
remembers, after a full green run, a key of the checked code in
`.git/checked-trees`: the tree of the working copy (uncommitted and
untracked files included, `.gitignore` honoured, computed with a temporary
index and `git write-tree`), the Python version and a hash of the
installed packages. For a known key only `privacy` and `shell` run again,
because the privacy scan also reads commit messages and tags, which change
without the tree; the script says which gates it skipped. A changed file,
another Python or another package version gives a new key and a full run.
`CHECK_FULL=1 tools/check.sh` forces a full run; CI always runs in full
(fresh clone, `CI=true`). The three blocks and where they go are in
`templates/check-cache.sh` (Appendix F); reference: session-snap 2.1.2.
A release then needs two full runs instead of five. Outside a clone (for
example an unpacked archive) there is no `.git`; since v12 block 1 then
falls back to `.git/checked-trees`, the key cannot be computed and
nothing is cached, instead of `set -e` ending `check.sh`.

**Every gate once per tree (since v23).** The cache now works per gate:
each gate that passes is noted with the same key in `.git/checked-gates`
(lines `<tree> py<version> deps-<hash> <gate>`, the last 500 kept), and a
gate that passed for the key is skipped (`SKIP  lint  passed before for this
tree`). So a run that stopped at a gate - a flaky test, a missing tool, an
interrupted run - starts the next time at the first gate that has not
passed, keeping every earlier result. This holds only while the content is
the same: after a fix of the code the tree is new and every gate runs again,
because a change made for one gate can break another (a change for the
tests can break `lint` or `types`). `privacy` and `shell` always run;
`CHECK_FULL=1` runs every gate; CI and `--only <gate>` never use the cache.
The result names how many gates were taken over (`2 gate(s) passed before
for this tree (<tree>); CHECK_FULL=1 runs them again`). The files lie in
`.git` of the clone: local, never committed, never pushed, gone with the
clone; `.git/checked-trees` of v7-v22 is still read. The cache is part of
`templates/check.sh`; `templates/check-cache.sh` holds the three blocks for
a project whose own `check.sh` carries the old whole-run cache.

**Parallel tests (since v21; test workers since v22).** `check.sh` runs
pytest with `pytest-xdist` (`-n <workers> --dist loadscope`: the tests of
one class or module stay on one worker, so `setUpClass` runs once per
worker). A worker is one process that runs a share of the tests; each
takes one thread. How many there are is the answer `TEST_WORKERS`
(chapter 11, "Answers given in advance"):

| `TEST_WORKERS` | Workers | When |
|---|---|---|
| `free` (default) | threads minus the load of the last minute, rounded, at least 1 (24 threads, load 11.48 -> 13) | other work on the machine (a long `mediatools shrink`) keeps its share; the tests still get everything that is idle |
| `all` | every thread | nothing else runs, or the tests must be as fast as possible whatever else slows down |
| a number, e.g. `8` | that many | fixed, comparable runs |
| `1` (or `0`) | one test after another | as before v21, for hunting a test that fails only in parallel |
| `ask` | asks `N of M threads free (load L) - run the tests on N workers? [Y/n]` in a terminal; no terminal or `--yes`: `free` | the behaviour of v21 |

The value comes from the environment (`TEST_WORKERS`, the older
`CHECK_WORKERS`), else from the answer files, else `free`; in CI
(`CI=true`) all threads of the runner (4 on public, 2 on private
repositories - source 35). The load is the mean of the last minute
(`/proc/loadavg`), an approximation, not a reservation. `pytest-xdist` is
a dev dependency; without it the tests run one after another with a note.
Measured: session-snap (2 cores) 113 s one after another, 38 s on 4
workers; session-snap 2.2.1 on the 24-thread machine with `shrink`
running: 21 s on 13 workers, the seven gates in 61 s. Tests with a fixed
wait (read 1 s, then expect text) break in parallel; they wait for their
text with a time limit instead. Since v22 `tools/pytest_progress.py` also
keeps pytest-xdist quiet: no "bringing up nodes..." lines, and no
`DeprecationWarning` about `fork()` in a multi-threaded process inside the
workers (the worker runs threads of its own, the program under test does
not).

**Tests of unchanged bundle files are skipped (since v21).** A project
copies some bundle files byte for byte. Their tests - in session-snap
`tests/test_release_tools.py`, 56 of 126 s - only repeat what the
dev-conventions repository tests at its tag. `tools/bundle.sha256`
(`manifests/github.sha256` or `manifests/forgejo.sha256` of the bundle,
`sha256sum` format) lists these files under their project path;
`tools/bundle_tests.py`, loaded from `tests/conftest.py` next to
`pytest_progress`, marks the listed test files as skipped while every
listed file matches. One changed or missing file, or no manifest, runs
everything; `CHECK_BUNDLE_TESTS=1` runs them anyway. Check by hand:
`sha256sum -c tools/bundle.sha256`.

**`--dist load` or `--dist loadscope`.** `loadscope` keeps the tests of one
module (test functions) or one class (test methods) on one worker (source
48); that saves a `setUpClass` per worker, but a module of many slow test
functions then runs on a single worker however many threads are free. The
bundle's own tests are such a case: 69 of 91 s lie in
`tests/test_release_tools_github.py`, 42 test functions with a fixture per
test; with `loadscope` the run could never become shorter than about 69 s,
with `load` (each test to the next free worker) it took 49 s instead of
91 s already on two threads. Projects keep `loadscope` from
`templates/check.sh`; a project whose slow tests are module-level functions
with function-scoped fixtures uses `--dist load`.

**The bundle checks itself (since v27).** Up to v26 the bundle's own
`scripts/check.sh` ran three gates - privacy, shell, and its 118 tests one
after another on one of 24 threads - and no check cache, so the pre-push
hook after a green run repeated every test. Since v27 it runs the seven
gates of this chapter on the Python code of the bundle (`scripts/`,
`templates/`, `tests/`): pycodestyle and pylint with line length 120 and
Google docstrings, mypy, bandit (over `scripts/` and `templates/`; the
tests start git and the scripts on purpose), and the tests on
`TEST_WORKERS` workers with `--dist load`. The tools come from the extra
`dev` of a `pyproject.toml` that builds no package (the bundle version is
the tag `vN`), installed once per clone into `.venv`, which `check.sh`
activates itself. The tests gate has no coverage threshold: most of the code
under test is shell, run in subprocesses. The check cache is the one of
`templates/check.sh`.

**Progress bar (since v21).** The last column names the module of the
test that finished last, i.e. the one that runs now; up to v20 it showed
the slowest module so far, which read like the running one. The summary
lists the five slowest tests and the three slowest modules.

# Installation pattern (`install.sh`)

Since v28 the installer is a bundle file: `templates/install.sh`, copied
as `install.sh` into the root of every project. A project edits only the
project block at its start; everything after the line `# --- end of project
block (do not edit below) ---` is identical to the bundle. The hash of
that part is in `manifests/install-body.sha256`; in a project:

~~~bash
sed '1,/^# --- end of project block/d' install.sh | sha256sum
~~~

The project block:

~~~bash
TOOL="example-tool"                  # command name, data folder, link
PYTHON_MIN="3.12"                    # oldest Python the tool supports
DEFAULT_REPO_URL=""                  # public repository, or empty: then install.conf names it
ALLOWED_SIGNERS=""                   # "<principal> ssh-ed25519 AAAA..." per line, or empty
PACKAGE_INDEX=""                     # default Python package index, or empty: PyPI
SYSTEM_PACKAGES=""                   # more "command=apt-package" pairs, e.g. "ffmpeg=ffmpeg"
POST_INSTALL=""                      # tool arguments run after the install, ";" between runs
~~~

A private host never goes into `DEFAULT_REPO_URL` (chapter 2, rule 13);
such a source is named per user in `install.conf`.

* **One file, with or without a clone.** The file can be downloaded alone
  and started as normal user. It installs **only release tags** `vX.Y.Z`,
  never a working tree, into `~/.local/share/<tool>/venv/` and links
  `~/.local/bin/<tool>`.
* **Sources, the first that answers** (each skipped source gets a note):
  1. `--from URL|PATH`;
  2. the clone the file lies in (its `pyproject.toml` names the tool): its
     remote `origin`, so only pushed tags are installed;
  3. the `REPO_URL` lines of `~/.config/<tool>/install.conf`, in their
     order (e.g. GitHub first, then the Forgejo mirror);
  4. `DEFAULT_REPO_URL` of the project block;
  5. the source noted in `install.state` by the last install.
* **`install.conf`** is read, never run: `REPO_URL=` (repeatable),
  `PACKAGE_INDEX=`, `ALLOW_PUBLIC_INDEX=yes|no` (default no); a wrong line
  stops with exit code 2 and `file:line`.
* **Integrity:** `git clone --depth 1 --branch vX.Y.Z` into a temporary
  folder; the fetched commit must be the one `git ls-remote` names for
  the tag.
* **Authenticity:** when `ALLOWED_SIGNERS` is set, `git verify-tag` with
  `gpg.ssh.allowedSignersFile` must accept the tag (git 2.34 or later); an
  unsigned tag or a foreign signer stops with exit code 4, without a way
  around. Without signers the run says that authenticity is not checked.
  Since v29 `tools/release.sh` signs the tags (answer `SIGN`, chapter 7);
  the first downloaded `install.sh` brings the key itself (trust on first
  use).
* **Python packages:** `PACKAGE_INDEX` first (`pip --index-url`, never
  `--extra-index-url`, which asks PyPI first and opens the way for
  dependency confusion); PyPI only with `ALLOW_PUBLIC_INDEX=yes`, with a
  note.
* **System packages:** `git`, `python3-venv` and the pairs of
  `SYSTEM_PACKAGES` (`openssh-client` when signers are set) are checked
  first; missing ones are listed with the full `sudo apt install ...`
  command and the script ends with exit code 3. It never calls `sudo`.
* Refuses to replace a file at `~/.local/bin/<tool>` that is not its own
  link; a venv whose Python vanished is moved aside with
  `mv --backup=numbered` and built again (nothing is deleted).
* Checks that the installed program reports the version of the tag.
* Leaves `~/.local/share/<tool>/install.sh` (a copy of itself, for updates
  without a clone) and `~/.local/share/<tool>/install.state` (source, URL,
  tag, commit, signature, date).
* Runs the `POST_INSTALL` runs of the tool (e.g. `desktop-entry` for the
  menu entry and icon the program writes itself, chapter 2 rule 10); a
  failing run is a note, the release stays installed.
* Moving from an old layout is the job of the new release at its first
  start (chapter 2), not of the installer.
* `--list` and `--latest` print only the tags; `<tool> update` step 1 uses
  `~/.local/share/<tool>/install.sh --latest` and then the same file
  without arguments.
* Output in the look of chapter 2, rule 12: the file carries the output
  functions of `tools/output.sh` itself, because a single downloaded file
  cannot source a library; a test keeps them identical.
* Exit codes: 0 installed, 1 failed, 2 wrong use or configuration, 3
  system package missing, 4 authenticity not proven.
* Tests: `tests/test_install_template.py` (15 tests, no network: bare
  repositories as `file://`, a fake pip via `PIP_INSTALL_CMD`, signed tags
  with throw-away SSH keys).
* The earlier per-project installers of the GitHub projects are the model
  of these rules; the template replaces them at the next release
  (Appendix C, item 42).

`tools/release.sh` offers the installation after a successful push and then
shows `~/.local/bin/<tool> --version` with the full path, so an active
development venv cannot shadow the result. A project without `./install.sh`
gets no question, only a note (since v28). By hand, as normal user:

~~~bash
cd ~/Projects/<tool> && ./install.sh vX.Y.Z && ~/.local/bin/<tool> --version
~~~

# Release process (`tools/release.sh`)

## What the script does, by branch type

~~~text
tools/release.sh [patch|minor|major] [-m MESSAGE] [--yes]
~~~

| Current branch | Action |
|---|---|
| `feature/<name>` | rebase onto `develop` -> gates -> `--no-ff` merge into `develop` -> question "Build the release now? [y/N]"; `n`: question "Push develop to origin?", done; `y`: continue as on `develop` |
| `develop` | release of the collected features: asks the part (empty answer = minor) and a one-line release message |
| `hotfix/<name>` | release as patch into `main` and back into `develop`; refused if the branch contains unreleased commits of `develop` |
| `main` | refused |
| anything else | refused |

A release then:

1. computes the version from the newest tag `vX.Y.Z` on `main` and the
   part, and checks that `__version__` still equals that tag,
2. requires a non-empty `## [Unreleased]` section and a non-empty release
   message,
3. sets `__version__` and the heading `## [X.Y.Z] - <date>`,
4. runs `tools/check.sh`; on failure it restores the two files, stops and
   has merged nothing into `main`; then the review in Beyond Compare when
   `REVIEW` is `show` or `gate` (since v29, see below),
5. commits `<tool> X.Y.Z`, merges into `main` with the message
   `<tool> X.Y.Z: <release message>` and tags `vX.Y.Z` with the same
   annotation (the tag name itself stays `vX.Y.Z`); since v29 the tag is
   signed when `SIGN` says so (see below),
6. brings `develop` up to `main` (fast-forward, otherwise a merge commit),
7. checks with `tools/same-code.sh` that `main`, `develop` and the tag are
   bit-identical; after a hotfix while `develop` collects features only
   `main` and the tag must be identical,
8. asks `Push main, develop and vX.Y.Z to origin? [y/N]`,
9. after a push asks `Install vX.Y.Z now (./install.sh vX.Y.Z)? [y/N]`
   and shows the installed version.

Before anything else the script refuses uncommitted changes, a `main` or
`develop` that differs from `origin`, and a `develop` that does not contain
`main` (hotfix not merged back).

| Option | Effect |
|---|---|
| `patch`, `minor`, `major` | version part; on a feature branch it also answers "Build the release now?" with yes |
| `-m`, `--message TEXT` | release message; asked for if missing |
| `-y`, `--yes` | answers every question with yes (release, push, install); requires `-m`; without a part `develop` releases a minor; never the review gate |
| `--review=R` | review before the merge for this run: `off`, `show` or `gate` (since v29) |
| `--sign=S` | signing of the release tag for this run: `auto`, `yes` or `no` (since v29) |
| `-h`, `--help` | prints the header of the script |

**Review before the merge (since v29).** The answer `REVIEW` decides
whether `release.sh` opens `tools/review.sh` (chapter 8) before it merges:

| `REVIEW` | Effect |
|---|---|
| `off` (default) | no review; the gates decide alone |
| `show` | after the gates, `tools/review.sh <base> <branch>` opens Beyond Compare; the run goes on (a missing `tools/review.sh` is only a note) |
| `gate` | as `show`, then the question "Reviewed and OK? [y/N]"; `n` stops the run before anything is merged (release: version and changelog restored). A person answers it - `--yes` does not, so an automated run with `gate` waits |

The base is `develop` for a feature branch and `main` for a release; a run
reviews once (a feature released at once is not shown twice). The default
`off` keeps releases quick; `gate` is for changes where a second look is
wanted, set for one run (`--review=gate`) or for a project in
`~/.config/<tool>/release.conf`.

**Signed release tags (since v29).** The answer `SIGN` decides whether the
tag is created with `git tag -s` instead of `git tag -a`: `auto` (default)
signs when `git config user.signingkey` names a key, `yes` requires a key
and stops before anything is built when none is set, `no` never signs. Git
signs with SSH when `gpg.format` is `ssh` (git 2.34 or newer). When
`gpg.ssh.allowedSignersFile` is set, the script checks the new tag at once
with `git verify-tag`; a refused signature stops before anything is
pushed. Signing needs the **private** key on the user's machine; the public
key only checks signatures and may be published. One SSH key can serve
for logging in to GitHub and for signing; GitHub wants it uploaded twice,
once with the key type "Signing Key", to show tags as verified (sources
49, 50). Set up once per user (normal user; writes only `~/.gitconfig` and
`~/.config/git/allowed_signers`):

~~~bash
git config --global gpg.format ssh && \
git config --global user.signingkey ~/.ssh/<key> && \
mkdir -p ~/.config/git && \
printf '%s namespaces="git" %s\n' "$(git config user.email)" "$(cat ~/.ssh/<key>.pub)" >> ~/.config/git/allowed_signers && \
git config --global gpg.ssh.allowedSignersFile ~/.config/git/allowed_signers
~~~

`<key>` is the private key file (e.g. `id_ed25519`); with the `.pub` file
instead, the private key must be loaded in the ssh-agent. The installer
checks the signature when its `ALLOWED_SIGNERS` names the same public key
(chapter 6).

## Feature (normal case)

~~~bash
cd ~/Projects/<tool> && git switch develop && \
    git pull --ff-only && git switch -c feature/<short-name>
~~~

Change code and tests, add a CHANGELOG line under `[Unreleased]`, then:

~~~bash
tools/check.sh && git add -A && git commit -m "<what and why>" && tools/release.sh
~~~

Answer `n` to collect the feature, `y` to release at once. To release the
collected features later:

~~~bash
cd ~/Projects/<tool> && git switch develop && \
    tools/release.sh
~~~

## Hotfix

~~~bash
cd ~/Projects/<tool> && git switch main && \
    git pull --ff-only && git switch -c hotfix/<short-name>
~~~

Fix, test, CHANGELOG line, then:

~~~bash
tools/check.sh && git add -A && git commit -m "Fix: <what>" && \
    tools/release.sh -m "<release message>"
~~~

If `develop` already holds changes that conflict with the fix (often in
`CHANGELOG.md`), the script stops after tagging, keeps `main` and the tag
local and prints how to finish the merge into `develop` by hand and push.

## Failure behaviour and undo

* Every stop prints the command that restores the previous state, e.g.
  `git switch develop && git reset --hard origin/develop`.
* A rebase conflict on a feature branch is aborted automatically; nothing
  changes. The script prints how to rebase by hand.
* Nothing leaves the machine before a push question is answered with `y`.

## Bit-identity check (`tools/same-code.sh`)

Every commit points to a *tree*: git's fingerprint over all file names and
contents. Equal tree hashes mean identical code, even if the commit hashes
differ (every merge creates its own commit).

~~~bash
tools/same-code.sh main develop v1.1.3
~~~

Output: one tree hash per reference and `Bit-identical: YES` (exit code 0) or
`Bit-identical: NO` with the differing files (exit code 1); exit code 2 for a
usage error or an unknown reference. Without the script:

~~~bash
git rev-parse 'main^{tree}' 'develop^{tree}' && git diff --stat main develop
~~~

# Review with Beyond Compare (four-eyes principle)

Every delivery from Claude is reviewed before it is released.

| What | How |
|---|---|
| A `.patch` file before applying | open it in Beyond Compare; the Text Patch view shows each file old/new side by side |
| A tarball with complete files | Folder Compare: project folder left, `.tar.gz` right (archives open like folders) |
| The applied branch against its base | `tools/review.sh develop HEAD` (left = old, right = new) |

`tools/review.sh LEFT RIGHT` (bundle, every project, Forgejo and GitHub):

~~~bash
tools/review.sh main feature/v10
~~~

* It first prints what is compared - ref, short commit hash and subject
  of both sides - and the changed files (`git diff --stat`), then
  announces "Opening Beyond Compare".
* It writes the complete content of both refs as **real files** into
  `left_<ref>@<hash>` and `right_<ref>@<hash>` below a new `mktemp -d`
  folder, through a temporary index; the working tree and the index stay
  untouched. `git difftool --dir-diff` is not used any more: it shows
  anonymous `/tmp/git-difftool.XXXX/left` and `right` folders and, for the
  right side, symbolic links into the working tree whenever that side
  equals the checked-out files (documented default, source 16; only
  `--no-symlinks` makes copies).
* It passes `-lefttitle=` and `-righttitle=` to Beyond Compare, so the
  path fields show `left: <ref> @ <hash>: <subject>` instead of a temp
  path (switches with `-` instead of `/` on Linux, source 17).
* Equal trees: it reports "No difference" and opens nothing.
* Return codes of Beyond Compare below 100 describe the comparison (same,
  different) and are no error; 100 and above stop the script (source 17).
* The folders stay until the next reboot, because `bcompare` may return
  before its window is closed.
* `command -v bcompare` must print a path. If it prints nothing, Beyond
  Compare is not installed as the `bcompare` command (check with
  `dpkg -l 'bcompare*' | grep '^ii'` and `flatpak list | grep -i beyond`).

Review flow: read the patch, apply it on a new branch, compare it with
`tools/review.sh` against its base, verify the hashes Claude reported,
then run `tools/release.sh`.

**Inside `release.sh` (since v29).** Instead of calling `tools/review.sh`
by hand, the review can be part of every release: `REVIEW=show` opens it
after the gates, `REVIEW=gate` also asks "Reviewed and OK?" and stops on
`n` (chapter 7). The same setting applies to every project, Forgejo and
GitHub; the default is `off`.

# Lessons learnt

| Incident | Cause | Rule |
|---|---|---|
| Half merge left on `develop` | the old script merged before the gates ran | gates run before any merge (now built in) |
| Two rules (secrets in the keyring, third-party upstream tools) stood for weeks only in the account skill, in no tag and no handover | chats changed the skill directly | the repository is the only source; the skill is a copy of `skill/SKILL.md` of the newest tag; a test checks the versions, every chat compares the skill with the tag first (chapter 10, v28) |
| A command chain could not delete the branch of a discarded patch and stopped after an `mv` had already run | the branch was still checked out after a stopped release; git refuses to delete it | commands start from the state a stopped run may have left; switch away before `git branch -D`; the next chain checks what already happened (chapter 10, v28) |
| The CI progress never showed 100 % for a job | its last steps fell between two queries, and a finished job was skipped | a finished job that was seen running gets one last line with full bar and duration (chapter 11, v28) |
| After a release stopped half-way, `<tool> update` accepted the next archive | the update script did not look at `.git/release-state` | a stopped release blocks every archive; `--resume` and `--abandon` (chapter 12, v28) |
| The handover PDF was delivered several times built from an older Markdown | the PDF was built by hand at a moment of Claude's choosing, once before the last patch | the PDF lies in the repository next to the Markdown and names its SHA-256; a test fails while they differ, so an outdated PDF cannot be pushed (chapter 10, v29) |
| The bundle's privacy gate stopped on a commit message and two code lines | an ambiguous short English word stood alone; the owner's private term lists reject it, and a bare allow-list entry would hide it everywhere | the wording rule: the two words never stand alone in a repository text, `tests/test_wording.py` checks every file (chapter 10, v29) |
| `install.sh` ran after a failed release | commands given on separate lines | instructions are one chain joined with `&&` |
| Fork of pivot (v30): the first privacy run of the fork had 21 findings, none of them ours | the scan read every upstream file and the lists of every tool | a fork scans only its own changes with the shared and the project's lists (chapter 14) |
| Fork of pivot (v30): pushing the gates branch failed in a hook | the pre-push hook inherits `GIT_DIR` of the pushing worktree | gate scripts unset the git variables of the calling hook (chapter 14) |
| `git status --short` used as a guard | it exits 0 whether clean or not | a guard must exit non-zero on failure (`test`, `git diff --quiet`, `[[ -z "$(git status --porcelain)" ]]`) |
| A chain stopped silently at `test` | `test` reports only by exit code | every guard prints why it stopped (pattern in chapter 10.5) |
| `tools/same-code.sh` called before the patch that adds it | instruction ignored the order of delivery | a command may only use what is already in the user's tree |
| Old `release.sh` released from `develop` by accident | the patch with the new script was not applied, the old one ran | check that the patch is applied (hashes) before running scripts it brings |
| A content exclusion list nearly disabled | an extra tag was added with a wrong edit | the exclusion list is changed only by adding tags; tests guard it |
| A Claude chat declared the live update of a running process impossible, although mediatools does it | the claim was made without looking at an existing implementation | before declaring something infeasible, check the reference implementations named in this handover (chapter 13) |
| A push stopped with `missing tool: pycodestyle` | the development venv was not active in that terminal | `check.sh` activates `.venv` itself (chapter 5) |
| shellcheck ran only when Claude remembered it | it was a delivery step, not a gate | shellcheck is the gate `shell` of `check.sh` (chapter 5) |
| Instructions wrote archives and downloads directly into the home directory | no rule for the place of such files | `~/Downloads` for everything downloaded or handed over, `mktemp -d` for temporary work, nothing loose in `~` (chapter 2, rule 9) |
| The release part had to be asked although the delivering side knew the change | the handover defined the parts but not who decides | Claude puts the part into `patch.info`; only own changes of the user are asked for (chapter 4) |
| The privacy gate passed in Claude's sandbox | there was no deny list, the scan checked nothing and returned success | without any local term the scan fails; only CI skips it (chapter 5) |
| A private e-mail address and the real name were in the public history | commits were made with the global git identity; the scan did not look at identities | no-reply identity per clone and globally (chapter 3); the scan checks author, committer and tagger (chapter 5) |
| Tests started programs and changed windows on the real desktop | the tests used the session's Wayland display and runtime folder | tests set their own environment and use only dummy processes (chapter 5) |
| A gate run hung for minutes in one test | `os.waitpid(pid, 0)` without a time limit | every wait for a child has a limit and reports what the child last printed (chapter 5) |
| Output pasted back into the terminal emptied 110 files | a line `a -> b` ran as a command with the redirection `> b` | output only as an attached file (chapter 10) |
| Instructions could not be read or checked | many commands on one line | one command per line, every option explained (chapter 10) |
| One release ran all gates five times, about ten minutes, for two different trees | `release.sh` and the pre-push hook each call `check.sh`; nothing remembered what was checked | each tree is checked in full once; later calls run only privacy and shell (chapter 5, `templates/check-cache.sh`) |
| `release.sh` went on with an empty pull request number after `gh pr create` failed with "GraphQL: Something went wrong" and only stopped at "required checks of pull request # failed" | the `die` inside `pull_request()` ran in the subshell of `$(...)` and was lost; GitHub's error was passing | create and merge are retried five times; without a number the script stops before checks and merge (chapter 11) |
| A GitHub release kept the user waiting minutes longer than needed, and the waiting was blamed on GitHub's queue | `release.sh` slept a fixed `RELEASE_WAIT` (90 s) after each of its four pushes, and nothing measured where the time went; the runs of session-snap 2.1.3 showed 0 to 4 s in GitHub's queue and about 2 minutes per gate job | poll until the checks are registered, then watch; every step is timed and summed up (chapter 11) |
| The review of dev-conventions v9 showed `left` and `right` temp folders and symbolic links on the right side; nobody could tell which refs were compared | `git difftool --dir-diff` links unchanged files of the right side to the working tree and does not name the sides | `tools/review.sh` copies both refs into folders named after ref and hash, titles both sides and announces what it opens (chapter 8) |
| German dialogs and messages in the bundle scripts and new German output in v9, although every project is English | the language was never written down as a rule | rule 11 in chapter 2: everything in English; dialogs end in `[y/N]` |
| The CI template of v15/v16 would have doubled the gate runs of a GitHub release and added about two minutes at the tag, while the only aim was finer messages | the template took over the per-gate steps and also ran the gates on every push to `main`/`develop` and on every tag, unlike the projects' own workflows (mediatools, session-snap, scanbench, filetag, cyberghost-gui), which gate pull requests only and give a tag a release check | `templates/ci.yml` gates each tree once: pull requests only, tag = release check, no branch-push runs, pip cache (chapter 2, rule 12; Appendix C, item 31) |
| session-snap 2.1.4 was published, but merging `merge/v2.1.4` into develop failed five times ("the base branch policy prohibits the merge") | develop held nothing new, so `merge/v2.1.4` was the tagged commit; `gh pr checks` also listed the finished checks of the tag run on that commit (release check passed, gates skipped), the watcher took them as the checks of the pull request and merged before its required checks had started | `gh pr checks <PR> --required` - only the required checks count; a test asserts every query carries `--required` |
| The first real run of the GitHub `release.sh` with polling (session-snap, v18) waited 600 s without a word although the checks had finished after 3 minutes, then claimed that GitHub had registered no checks | the script asked `gh pr checks <PR> --json name`; gh 2.45 (Ubuntu 24.04, Pop!_OS) has no `--json` for this command, and the error was thrown away (`2>/dev/null`); the fake `gh` of the tests accepted `--json`, so the tests stayed green | `gh pr checks` only in its plain, tab-separated form; every answer of gh is shown while waiting, with a line every `RELEASE_HEARTBEAT` seconds; the fake `gh` refuses `--json` like gh 2.45, and a test asserts the script never asks for it |
| The waiting for CI showed nothing about what runs: "Checks of PR #14 ..." and then minutes of silence | the watcher read only the state of each job (pending/pass/fail), not its steps, and its heartbeat came every 2 minutes | one progress line per job when its step changes (bar, done/total, running step, seconds since start), repeated every `RELEASE_HEARTBEAT` seconds (chapter 2 rule 12, chapter 11) |
| The release tests failed on GitHub (session-snap PR #14) while they passed locally | v17 set `FORCE_COLOR=1` in CI; the tests passed their environment on to the script, the colour codes split `DONE  v1.2.0 ...`, and the bundle tests had never run with `FORCE_COLOR` | the release tests set `NO_COLOR=1` (it wins); every bundle test is run once with `FORCE_COLOR=1 CI=true` before a delivery |
| Bundle v17 carried eight compiled Python files (`__pycache__/*.pyc`); the four-eyes review showed them as binary additions after the tag was pushed | Claude ran the tests in the repository it committed from, `git add -A` took the caches along, the bundle had no `.gitignore`, and the tree check only proved that the user got exactly what Claude built | the bundle has a `.gitignore`; Claude runs tests with `PYTHONDONTWRITEBYTECODE=1` and `-p no:cacheprovider` and lists the files of a commit (`git show --stat`) before delivering; the review in Beyond Compare comes before the tag |
| A transient failure (GitHub error, interrupted run, flaky test) forced a complete new run | nothing remembered which gates had passed, and a new release run built a new release commit, so GitHub ran the CI again for the same content | v23: each gate once per tree; `release.sh --resume` continues with the same commit (chapters 5, 11) |
| A new bundle file broke a project test (`tests/test_apply_release.py` of session-snap) | the test copied a fixed list of bundle files into its test repository; `release.sh` of v22 needs `tools/answers.sh` | such tests take the list of files from `tools/bundle.sha256` (Appendix C item 37) |
| `cp -n` printed a warning on Ubuntu 24.04 | coreutils 9.4 warns that `-n` is not portable and may change | `cp --update=none` (coreutils 9.3 and later) |
| session-snap 2.2.1: the gates showed 1186 s although they ran 61 s | the question of `check.sh` waited for an answer inside the gates, and `release.sh` measured `check.sh` as a whole | v22: questions can be answered in advance, the test workers take the free threads without asking, and waiting time is listed apart from the tool's time (chapter 11) |
| session-snap 2.2.0 took 17 minutes, 9 of them CI runs on identical content | GitHub's merge button wrote new merge commits; `develop` needed a third pull request for a commit whose content the second had just checked; the release tree was gated locally in full again although only version and changelog differed | v21: one local build, one CI run on exactly the commit that is published, then a direct push of that commit (chapter 11) |
| Half of the test time of a small project went into the tests of the bundle scripts, in every project and both CI runs | the copied tests ran although the copied scripts were unchanged | v21: manifest of the copied files, their tests are skipped while all match (chapter 5) |
| The colours were missing in `mediatools update` | the update script writes its log through `tee`, so standard output is a pipe and every program decides against colour | `FORCE_COLOR=1` when the terminal is real, the log gets the text without codes (`reference/mediatools-apply-release.sh`) |
| A question of `release.sh` waited unnoticed while the user worked in other windows | a question only printed text into a terminal that was in the background | v21: bell and desktop notice before every question (chapter 11) |
| session-snap 2.1: the icon existed only as a string in the code and as a generated file in `~/.local`; no samples of the privacy lists | files needed outside the clone were not part of the repository | the repository is complete: run-time files as real files, samples of every local file in `examples/`, the developer guide says where they go (chapter 2, rule 10) |
| filetag 0.3.1: `filetag analyze` printed the file list without a heading and then only `... sending file`, `... frame 1/6`; the user noticed late that a new file had started, and "the video duration cannot be read" hid the cause "moov atom not found" | the output had no rule for a loop over several units, and the error message kept only the tool's own summary | work in units: heading, `<Unit> n/N` before the progress, one result line per unit and per run, the cause from the helper program (chapter 2, rule 12; fixed in filetag 0.4.0) |
| filetag 2026-11-29: the update stopped with "develop differs from the base of the patch" | an archive applied by hand had stayed in `~/Downloads`; the next run treated it as new | an archive whose result tree is already in the history of `origin/<base>` is "applied before" and moves away without a question (chapter 12; filetag 0.3.1) |
| filetag 0.3.2: an older delivery in the releases folder would have been overwritten by a newer one of the same name | `mv` without backup | every move into the releases folder uses `mv -v --backup=numbered` (chapter 12) |
| The v23 release of filetag was blocked twice on GitHub | "Require linear history" was on and "Allow merge commits" off, while the conventions use merge commits; the settings list of v23 named neither | the settings list names both (chapter 11) |
| Publishing the bundle (v26): its privacy gate passed with a fraction of the terms that one tool's own scan uses | the bundle scan read only the list files; that tool also takes the names of the folders below its library folder as terms | private term sources in `~/.config/dev-conventions/privacy/sources.txt` (`folders`, `list`); a source that cannot be read fails the scan (chapter 5) |
| The bundle's own tests ran one after another on one of 24 threads and twice per push (check, then the hook) | the bundle's `scripts/check.sh` did not follow chapter 5 - no workers, no check cache, no Python gates | v27: the bundle runs the seven gates with `.venv`, `TEST_WORKERS`, `--dist load` and the check cache (chapter 5) |
| filetag chat 2026-11-30: five attempts found no video in a media folder that holds tens of thousands of non-empty videos | GNU `find` rounds the file size up to whole units before comparing: `-size -1G` matches only empty files, `-size +1M -size -1G` nothing (source 39) | size limits of `find` in bytes: `-size +1048576c -size -1073741824c` (chapter 10) |
| The conventions said how a change is released, not how the code is cut; nothing kept a later change from breaking a module that an earlier change had built and tested | design rules were missing | v32: chapter 15 - published interfaces first, one hidden decision per module, and an existing, tested module is changed only after discussion, with a limited scope, unchanged tests and a review |
| session-snap 2.3.2 to 2.4.1 changed behaviour, added the module `browser_state.py` and the key `relaunch` without a change below `docs/`; mediatools brought its manuals up to date in releases of their own and still missed nine places | "documentation changes together with the code" was a rule without a check | v33: a test in the gate `tests` compares documentation and code of the same commit (chapter 16) |
| session-snap: the decision to keep an own record of Chrome windows stood in no decision record | nothing asked for one | an announced change adds or names a record, or says why there is none (chapter 16) |
| The fork's security gate failed with a JSON error | `cargo audit` wrote TLS warnings about an unreadable CA certificate into its JSON report | chapter 14, note on CA certificates; v34: `json_report` skips log lines and shows the raw output when there is no report (chapter 5) |
| Found while fixing it: `own_gates.py` passed with "no finding" although mypy or pycodestyle had stopped at a broken configuration file | only lines that look like a finding were read, the exit code was ignored | v34: a checker that could not check fails the gate and its output is shown (chapter 5) |
| The first archive of session-snap 2.4.0 read a real browser profile in a test; the owner's gate stopped it | the test did not isolate `HOME`, and the sandbox that built it has no profile | every test runs with `HOME` and the `XDG_*` folders in a temporary folder (chapter 5) |
| The tray icon of one of the owner's tools was missing after a reboot; three rounds of diagnosis were needed | its autostart entry lay in the encrypted home folder, which was still locked when systemd made the units; the rule was written down nowhere | v35: machine-wide entry, `Exec=` outside the home folder, check after the next login (chapter 2, rule 16) |

# Working with Claude across chats

Claude has no access to the local repository and no memory of the files of
an earlier chat; every chat starts with an empty workspace. The protocol:

## Synchronise the code base by tree hash

Before Claude builds anything, the user sends:

~~~bash
git -C ~/Projects/<tool> rev-parse 'develop^{tree}'
~~~

If the hash equals the one Claude reports for its base, both work on
bit-identical code. Otherwise the user hands over the current source.

## Hand over the source

Whole project:

~~~bash
git -C ~/Projects/<tool> archive --format=tar.gz -o ~/Downloads/<tool>-src.tar.gz develop
~~~

Only the files a change touches (keeps the transfer small):

~~~bash
git -C ~/Projects/<tool> archive --format=tar.gz -o ~/Downloads/<tool>-files.tar.gz \
    develop <path> <path>
~~~

`git archive` packs exactly the files committed in the branch - no `.git`,
no `.venv`, no uncommitted edits, no local configuration with secrets.

## How Claude rebuilds the repository and creates patches

1. **Rebuild the base:** unpack the archive, `git init`, commit everything
   as one "base" commit on `develop`. The history is not needed: a patch
   only describes the change against a content. The base tree hash equals
   the user's `develop^{tree}` as long as the archive is complete and
   unaltered.
2. **Work like the user:** branch `feature/<name>` (or `hotfix/<name>`),
   commits, run `tools/check.sh` with the real gates (shellcheck included)
   in a venv, for every Python version of the CI matrix.
3. **Create the patch:**

   ~~~bash
   git format-patch -o out/ develop..feature/<name>
   ~~~

   One file per commit in mailbox format: author, date, commit message,
   then the diff. That is why `git am` can re-create real commits,
   including new and deleted files and the executable bit.
4. **Verify before delivery:** apply the patch with `git am` on a fresh
   clone of the base and compare with Claude's working copy. Scan the
   patch for private terms.
5. **No version number:** patches contain code, tests and a CHANGELOG entry
   under `[Unreleased]`; the user releases with `tools/release.sh`.
6. **Pack the patch archive** (format below) so that `<tool> update` can
   apply and release it without questions (chapter 12).

## The patch archive

One archive per change, named after the branch, never after a version:

~~~text
<tool>-<kind>-<name>.tar.gz          kind = feature | hotfix
  <tool>-<kind>-<name>/
    patch.info
    0001-<subject>.patch
    0002-<subject>.patch ...
~~~

`patch.info` holds `key=value` lines:

| Key | Meaning |
|---|---|
| `branch` | `feature/<name>` or `hotfix/<name>` |
| `base` | branch the patch starts from: `develop` (feature) or `main` (hotfix) |
| `base_tree` | tree hash of `base` that Claude built on |
| `tree` | tree hash after `git am` |
| `blob` | instead of the two tree hashes when Claude knew only some files: one line per file, `blob=<path> <hash before> <hash after>` |
| `release` | `patch`, `minor`, `major` (decided by Claude, chapter 4) or `none` (merge into `develop` only) |
| `message` | one-line release message |
| `docs` | since v33: `changed`, or `none - <reason>` as in the comment of `CHANGELOG.md` (chapter 16) |
| `decision` | since v33: `<NNNN>` of the record the change adds or follows, or `none - <reason>` (chapter 16) |

With `release=none` the change is only merged into `develop`. The tree of
`develop` after such a merge is predictable (it is the merged content), so
Claude can build the next patch on it and several changes can be chained
in one update run. After a real release the tree is not predictable in
advance (`tools/release.sh` writes the date into the CHANGELOG): a patch
after a release is built on the tree hash the user reports.

**Why `git format-patch` and not `diff -Naur`:** `diff -Naur old new`
produces a plain unified diff (`-N` treats missing files as empty, `-a`
text, `-u` unified, `-r` recursive). It carries no author, no message, no
file modes, and it is applied with `patch -p1`, which creates no commit.
`git format-patch` + `git am` keep all of that and fail loudly instead of
half-applying when the base differs.

**When the tree hash of a rebuilt archive differs from the original:**
files marked `export-ignore` in `.gitattributes` are left out of the
archive, `export-subst` files are rewritten, and line-ending conversion can
change content. None of this is used in the projects so far; the final
hash comparison after applying the patch reveals it anyway.

## Verification when only some files are known

If Claude received only the files a change touches, it cannot predict the
tree hash of the whole project. It then reports the **blob hashes** (git's
fingerprint of one file's content) of the touched files before and after
the patch:

* **Before:** the apply command refuses unless the user's files carry the
  expected blob hashes.
* **After:** `git rev-parse HEAD:<path>` for each file must print the
  hashes Claude reports.
* `git am` itself is a second guard: if a context line differs, it stops
  with "patch does not apply" and changes nothing.

## Apply a delivered patch

Claude delivers one chain per patch with the expected hashes filled in.
Pattern (file-level guard, then branch, apply, show result):

~~~bash
cd ~/Projects/<tool> && \
    git switch develop && git pull --ff-only && \
    { test "$(git rev-parse develop:<path1> develop:<path2> | paste -sd' ' -)" \
        = "<blob1> <blob2>" || \
      { echo "STOPP: develop differs from the patch base" >&2; false; }; } && \
    git switch -c feature/<name> && git am ~/Downloads/<patch-file>.patch && \
    git rev-parse HEAD:<path1> HEAD:<path2>
~~~

Then review (chapter 8) and run `tools/release.sh` on the feature branch.
`git am --abort` undoes a failed application. If the patch changes
`tools/release.sh` itself, the new script runs from the feature branch.

## Rules for Claude in every chat

* Read this handover first; follow the layout, gates and release rules.
* Ask for the tree hash and, if it differs, for the source archive (or the
  touched files) before building; never build on an assumed base.
* State for every command whether it runs as normal user or with `sudo`,
  and why; explain the options.
* Give instructions as one chain that stops at the first error, written
  **one command per line**: each line ends with `&& \`, guards in braces
  stand on their own line. Below the block, explain **every** command and
  **every** option and argument in a numbered list (what it does, why it
  is needed now, what it writes). A long command on one line cannot be
  read or taken apart by a person.
* Every guard prints why it stops.
* **Command blocks (v28):** every block starts with the separator
  function and puts a visible box before each command, so the output of
  each command can be told apart; the chain ends with an abort box:

  ~~~bash
  box() { printf '\n+%s+\n| %s\n+%s+\n' "$(printf -- '-%.0s' {1..74})" "$1" "$(printf -- '-%.0s' {1..74})"; } ; \
  box "1/2 <command>: <expected output>" && \
  <command> && \
  box "2/2 <command>: <expected output>" && \
  <command> || \
  box "ABORT: a step failed - see the message above this box"
  ~~~

  Before the block Claude says what each command should print and why
  (also why no output is the expected result); blocks carry the language
  tag `bash`.
* **Wording rule (v29):** the two ambiguous English words for the upper
  and the lower end ("t-o-p" and "b-o-t-t-o-m") never stand alone in any
  text of a repository - code, comments, documentation, commit messages,
  tag annotations. A hyphen separates words, so a hyphenated form counts as
  the bare word. Precise words take their place: `toplevel` (as in `git
  rev-parse --show-toplevel`), start and end, first and last, upper and
  lower, head and tail. The owner's private term lists reject the bare
  words, and an allowed phrase must never be one of them alone.
  `tests/test_wording.py` checks every file of the bundle.
* **Commands start from the state a previous run may have left (v28):**
  the branch that is still checked out, files already moved, steps already
  done. Before `git branch -D <branch>`, always switch away from that
  branch first (`git switch develop`), because git refuses to delete the
  checked-out branch ("cannot delete branch ... used by worktree"). When a
  chain stopped half-way, the next chain first checks what already
  happened (guards with a message) and does not repeat steps that changed
  something. `git branch -D` only on the user's explicit request; before
  it, print the branch tip (`git rev-parse --short <branch>`), so the
  commits can be restored with `git branch <name> <hash>`.
* Size limits of `find` are written in bytes (`-size +1048576c -size
  -1073741824c`), never with a unit for an upper limit: GNU `find` rounds
  the size up to whole units before comparing, so `-size -1G` matches only
  empty files and `-size +1M -size -1G` nothing (source 39).
* Ask for command output as an attached file, never as text pasted back
  into a terminal: a pasted line such as `a -> b` is run as a command and
  the shell truncates the file `b` (incident: 110 files emptied).
* Never move, overwrite or delete the user's working data (videos, images,
  documents, configuration). Try things in an own sandbox or a `mktemp -d`
  copy first; back up before every change the user asked for.
* A command may only use what already exists in the user's tree.
* Deliver patches without a version number, as patch archive with
  `patch.info` (part and message decided by Claude, chapter 4); deliver
  new versions of documents with a version in the file name
  (`name_vN_YYYY-MM-DD`).
* Before calling something infeasible, check the reference
  implementations named here (live update: chapter 13).
* Offer downloads before the instructions that use them.
* Every file an instruction creates or expects goes to `~/Downloads`
  (downloads, archives, patches, hand-over archives) or into a
  `mktemp -d` folder (temporary work), never loose into `~`.
* Keep the repository complete (chapter 2, rule 10); a file that is only
  generated or only local is reported and proposed for the repository.
* Never commit secrets; scan deliveries for private terms.
* No unrequested changes: further findings are listed as proposals.
* Everything Claude writes into a repository is English (chapter 2,
  rule 11): code, names, comments, dialogs, messages, documentation,
  commit messages, test data. Claude checks existing projects for German
  and reports it as a finding.
* For the four-eyes review Claude gives `tools/review.sh <base> <branch>`,
  not `git difftool`.
* **The bundle stays in sync (v28).** The repository
  `peddanet/dev-conventions` is the only source; the account skill is a
  copy of `skill/SKILL.md` of the newest tag, never the other way round.
  No chat changes the skill directly: a chat that needs a new rule writes
  a copyable block "For the dev-conventions bundle (vN+1)", the user hands
  it to the chat that builds the next version. A bundle version is done
  only when all four steps are done:
  1. patch archive with every touched file: handover
     `docs/dev-conventions-handover.md` and, built from it as the last
     step before the commit, `docs/dev-conventions-handover.pdf`
     (`docs/build-pdf.sh`), `skill/SKILL.md`, the README section "New in
     vN", scripts, templates and tests, the manifests
     (`manifests/make.sh`);
  2. the user applies it (`git am`), the bundle gates pass
     (`scripts/check.sh`), annotated tag `vN`, push;
  3. the artifact "dev-conventions bundle vN (<date>)" republished from
     the tag;
  4. the account skill renewed from `skill/SKILL.md` of the tag, byte for
     byte (Claude proposes it, the user saves it).

  Since v29 the handover Markdown and its PDF carry no version in their
  names: git and the tag version them, and the version stands in the
  document. Both are committed together. `docs/build-pdf.sh` writes the
  SHA-256 of the Markdown into the subject field of the PDF, and
  `tests/test_handover_pdf.py` fails while the PDF names another
  Markdown - so the gates refuse a push with an outdated PDF, and no PDF
  is built outside this step. A copy for download is the PDF of the tag
  (delivered files keep version and date in their names, e.g.
  `dev-conventions-handover_v29_<date>.pdf`).
  `tests/test_versions.py` keeps the repository consistent (the version in
  the skill = the version in the handover = the README section; the
  reference SHA-256 values in the skill = the files). At the start of every chat
  Claude compares the loaded skill with `skill/SKILL.md` of the newest
  tag; a difference is reported with its lines before any work, and what
  stands only in the skill is carried into the next version.
* Where the bundle is kept, so that every chat finds the right one:
  - the repository `peddanet/dev-conventions` (public on GitHub since v26), clone
    `~/Projects/dev-conventions`; every bundle version is an annotated
    tag `vN`, and `main` equals the newest tag;
  - the tarball `dev-conventions-bundle_vN_<date>.tar.gz`, made from the
    tag, never checked into the repository:
    `git -C ~/Projects/dev-conventions archive --format=tar.gz
    --prefix=dev-conventions/ -o ~/Downloads/dev-conventions-bundle_vN_<date>.tar.gz vN`;
  - the artifact "dev-conventions bundle vN (<date>)" on claude.ai, slug
    `18895617-17b2-44d0-bf80-506b19c49d49`: all text files of the newest
    tag (scripts as `<name>.txt`, no archive and no PDF - the host
    refuses them) and a page with their SHA-256. Claude republishes it
    after every tag; when its title names an older version than the
    newest tag, it is outdated and Claude says so.
- **Forks of other people's projects** (chapter 14, v30): read upstream's
  contribution rules first; nothing of the conventions enters the pull
  request; the gates live on the orphan branch `tooling/gates`; remotes
  over SSH; texts for upstream are prepared as files, the owner publishes.
- **Design and architecture** (chapter 15, v32): before changing an
  existing, tested module follow its last section - discuss first, agree
  the scope, leave existing tests unchanged, name every touched module in
  the delivery. New code goes into a new module where possible.
- **Documentation in step with the code** (chapter 16, v33): before a
  delivery run `tools/build_docs.sh` and commit what it changed; answer
  `docs` and `decision` in the changelog and in `patch.info`; a red
  `test_docs_current` is never answered by weakening the test.

# Forgejo and GitHub

The workflow and the questions are the same on both platforms; they
differ only where the server enforces rules.

| Aspect | Forgejo, self-hosted | GitHub with branch protection (mediatools) |
|---|---|---|
| Integration into `develop`/`main` | local `git merge`, then `git push` | push the branch, pull request, wait for the required checks, merge on the server |
| Who runs the gates | `tools/check.sh` locally and the pre-push hook | the same, plus CI (`gates (3.12)`, `gates (3.14)`) as required checks |
| Release branch | not needed: the version commit is merged locally | short-lived `release/X.Y.Z`: it carries the locally built release commit to GitHub for the checks (since v21; before, the release commit was merged by GitHub) |
| Back into `develop` | fast-forward or local merge | since v21 `develop` gets the same commit as `main` in the same push; only when a rule wants pull requests (fallback) the helper branch `merge/vX.Y.Z` and its pull request |
| Tag | annotated tag on the local merge commit, pushed | since v21 the same: tag on the local merge commit, pushed with `main` and `develop` in one atomic push; CI checks tag = version |
| Tool | `git` | `git` and `gh` (`gh pr create`, `gh pr checks <PR> --required` without `--json`, `gh run view --json jobs`, `gh pr merge --merge --subject ...`; sources 20, 21, 23) |

`tools/release.sh` therefore exists in two variants with the same command
line, the same questions and the same refusals; only the block
"integrate" differs. GitHub registers the checks of a new push with a
delay. The GitHub variant therefore asks GitHub after each push every
`RELEASE_POLL` seconds (default 5) with `gh pr checks <PR> --required`
whether required checks are listed (only those count: the head commit can
also carry the finished checks of another run - when develop holds
nothing new, `merge/vX.Y.Z` is the tagged commit itself, and its tag run
with the release check and the skipped gates is already done), at most `RELEASE_WAIT` seconds (default 600; source
20); every new answer of gh (e.g. "no checks reported on the ... branch")
is printed, and a line every `RELEASE_HEARTBEAT` seconds (default 30)
with the time waited so far. Then it watches the checks until they
finish, without a time limit, with the same command every `RELEASE_POLL`
seconds: one line per change of a check (time, name, pending/pass/fail);
for every running check the jobs of its CI run (`gh run view <run> --json
jobs`, read with python3) give one progress line per job whenever its
step changes - a bar of the finished steps, done/total, the running step
(e.g. `Run actions/setup-python@v6`, `gate: tests`, "queued for a
runner") and the seconds since the job started; while nothing changes
the progress lines are printed again every `RELEASE_HEARTBEAT` seconds,
so a hanging step shows. A job that finishes after it was seen running
gets exactly one last line - full bar after success (else the steps that
ran, without skipped ones), its duration from start to end - before the
"pass" or "fail" of its check, because its last steps often fall between
two queries (since v28). Five answers in a row without checks stop it;
when a check is red it prints the last 40 lines of `gh run view <run>
--log-failed` (sources 20, 27). The release check of a tag is watched the
same way (`gh run view <run> --json status,conclusion` plus the progress
of its jobs). The script uses `gh pr checks` only in its plain form: gh
prints one tab-separated line per check (name, state, elapsed, link)
when its output is not a terminal, in every version; `--json` for this
command is missing in gh 2.45, the version of Ubuntu 24.04 and Pop!_OS
(v15 to v18 used it and waited `RELEASE_WAIT` seconds without a word).
gh exits 1 or 8 for failed or pending checks although it answered, so
the script reads the lines, not the exit status. If no check appears within `RELEASE_WAIT`, it stops and merges
nothing. The CI run of a new tag is awaited the same way. It merges with
`gh pr merge <PR> --merge --subject "<tool> X.Y.Z: <message>"` so that the
merge commit carries the release message as on Forgejo. Branch protection
with "require branches to be up to date" guarantees that the merge result
has the tree the checks tested, so `tools/same-code.sh` still applies.

| Variant | Status |
|---|---|
| Forgejo (`tools/release.sh` in this bundle, Appendix A) | in use (Forgejo reference project) |
| GitHub (`tools/github/release.sh` in this bundle) | in mediatools 1.14.0 and session-snap 2.1.x; 37 tests with a fake `gh` that behaves like gh 2.45 (`tests/test_release_tools_github.py`); polling and time measurement since bundle v9, visible wait and job progress since v19, required checks only since v20 |

The GitHub variant additionally has `--merge-only` (merge a feature into
`develop` without a release), uses `RELEASE_WAIT` and `RELEASE_POLL` (see
above), retries `gh pr create` and `gh pr merge` up to five times,
`RELEASE_RETRY_PAUSE` seconds apart (default 10; GitHub answers now and
then with a passing server error or refuses a merge right after green
checks; a pull request created despite an error is found and reused),
stops when no pull request number results, and runs `tools/after-install.sh vX.Y.Z` after the installation if
the project has one (mediatools: reload of a running shrink). The Forgejo
variant gets `--merge-only` when the Forgejo reference project adopts the update command.

**One CI run per release (since v21).** Up to v20 a GitHub release ran the
CI three times: on the feature pull request, on the release pull request
and on `merge/vX.Y.Z`, because GitHub's merge button wrote a new merge
commit on `main` that `develop` then had to receive through a third pull
request - with the same content (session-snap 2.2.0: 3 x 3 minutes of 17;
plus a second full local gate run on the release tree). Since v21 the
script builds everything locally as the Forgejo variant does - `--no-ff`
merge of the feature into `develop`, release commit, `--no-ff` merge into
`main` with the release message, annotated tag, `develop` moved to the
same commit - runs the gates once on that state, pushes it as
`release/X.Y.Z`, opens the pull request into `main` and waits for its
required checks. They run on exactly the commit that is then published:
`git push --atomic origin <commit>:main <commit>:develop vX.Y.Z` (all or
nothing, never forced). GitHub accepts a direct push to a protected branch
once the required checks of that commit have passed (sources 29, 30); the
open pull request then shows as merged (source 31). A feature without a
release goes the same way: merge into `develop` locally, its pull request
checks that commit, then `develop` is pushed. Side effect: no merge commit
is written by GitHub any more, so no commit carries the GitHub profile
name as author.

| Situation | What `release.sh` does |
|---|---|
| direct push accepted | `main`, `develop` and the tag are the checked commit; helper branches on origin are deleted |
| GitHub refuses the direct push (a rule wants pull requests) | it says so, merges the pull request as up to v20, tags the merge commit and brings `develop` up through `merge/vX.Y.Z` (one more CI run, as before) |
| `main` or `develop` on origin changed during the run (somebody else pushed) | nothing is published; local `main`/`develop` go back to the state of origin, the tag is deleted, the work branch keeps its commits; start again - the new state is gated and checked in full |
| any other stop before the push | local `main`/`develop` go back to the state of origin (they held only this run's local merges) |
| hotfix while `develop` collects features | `develop` gets the hotfix through a local merge; both states are checked by two pull requests whose CI runs at the same time, then pushed together |

Every shortcut compares content, never time: the check cache keys on the
tree, the publish is a fast-forward of exactly the checked commit, the
manifest compares SHA-256 sums. Parallel work therefore cannot slip
through; it costs a new run.

**GitHub settings for this (per repository, by hand).** In the classic
branch protection of `main` and `develop`: "Require a pull request before
merging" off; "Require status checks to pass" on with `gates (3.12)` and
`gates (3.14)`, their source set to **GitHub Actions** (with "any source"
anybody with write access may set a status by API - sources 32, 33);
"Do not allow bypassing" (`enforce_admins`) on; force pushes and deletions
off. For collaborators: a ruleset "review by owner" on `main` and `develop`
with "Require a pull request before merging", 1 approval, bypass list
"Repository admin - always": collaborators need a reviewed pull request,
the owner's `release.sh` pushes directly and still needs green checks
(rulesets and protection rules are aggregated, the strictest applies -
source 34). A rule alone without an approval (0 approvals, as up to v20)
protects against nobody: the author merges his own pull request.

Since v24 the list also names (they blocked the v23 release of filetag
twice):

* **"Require linear history" off** on `main` and `develop`: it forbids
  merge commits on the branch (source 43), and the conventions write merge
  commits (chapter 3).
* **Merge methods** in the repository settings, section "Pull Requests":
  **"Allow merge commits" on**, **"Allow squash merging" off**, **"Allow
  rebase merging" off** (sources 44, 45). Squash and rebase merging write
  no merge commit; squash also replaces the commits of the feature by one.
* **"Require branches to be up to date before merging" on** (in "Require
  status checks to pass"): a pull request is merged only when it contains
  the current `develop`, so the checks tested exactly the result
  (chapter 3).

**Questions in the foreground (since v21).** Every question of both
`release.sh` variants and of `check.sh` calls `attention` of
`tools/output.sh` first: the terminal bell (to `/dev/tty`, never into a
log) and, when a desktop session and `notify-send` (package
`libnotify-bin`) exist, a notice with urgency critical, which by the
notification specification does not expire by itself (package: source 36). Only when standard
input is a terminal and not in CI. `NO_NOTIFY=1` switches the notice off.
Raising the terminal window itself is not possible from a script in a
generic way under Wayland; on COSMIC it would need the toplevel manager
that session-snap uses.

**Answers given in advance (since v22).** Every question of both
`release.sh` variants and of `check.sh` - except the version part and the
release message, which come from the command line - has a key whose
answer can be set before the run (`tools/answers.sh`, sourced by the
scripts):

| Key | Question | Values | Default |
|---|---|---|---|
| `RELEASE_NOW` | feature branch: "Build the release now?" | yes, no, ask | yes |
| `MERGE_ONLY` | feature without release: "Merge <branch> into develop (push, PR, checks)?" (Forgejo: "Push develop to origin?") | yes, no, ask | yes |
| `PUBLISH` | "Publish vX.Y.Z ...?" (Forgejo: "Push main, develop and vX.Y.Z to origin?") | yes, no, ask | ask |
| `INSTALL` | "Install vX.Y.Z now?" | yes, no, ask | yes |
| `REVIEW` | review in Beyond Compare before the merge (since v29, chapter 7) | off, show, gate | off |
| `SIGN` | sign the release tag (since v29, chapter 7) | auto, yes, no | auto |
| `TEST_WORKERS` | test workers of `check.sh` (chapter 5) | free, all, a number, ask | free |

`PUBLISH` stays `ask` by default: it is the only question before a step
that cannot be taken back (tag and push). The answers are read in this
order, the later winning: the built-in defaults; `~/.config/dev-conventions/release.conf`
(all projects); `~/.config/<tool>/release.conf` (this project, `<tool>` =
the name in `pyproject.toml`); the options of `release.sh`
(`--release-now=`, `--merge-only=`, `--publish=`, `--install=`,
`--review=`, `--sign=`, `--test-workers=`). `XDG_CONFIG_HOME` replaces `~/.config` when it is an
absolute path. The files hold lines `KEY=VALUE` and `#` comments; they are
read, never executed, and an unknown key or value stops the run with exit
code 2, naming file and line. The run prints at its start which answers
apply and where each comes from, e.g. `answers: RELEASE_NOW=yes
MERGE_ONLY=yes  PUBLISH=ask  INSTALL=no (option)  REVIEW=off  SIGN=auto
TEST_WORKERS=free`;
an answer given in advance is printed with the question instead of asked
(`Install v2.2.2 now? [y/N] n  (given: INSTALL=no, option)`). `--yes`
answers every question with yes, as before. The bundle ships
`examples/release.conf.sample` with every key and its default:

~~~bash
mkdir -p ~/.config/dev-conventions && \
cp --update=none ~/Projects/dev-conventions/examples/release.conf.sample ~/.config/dev-conventions/release.conf
~~~

(normal user; `--update=none` never overwrites an existing file. Not `cp -n`:
since coreutils 9.2 `-n` exits with failure when it skips, and coreutils 9.4
of Ubuntu 24.04 warns that its behaviour may change; `--update=none`
exists since coreutils 9.3 - source 37).

**Resume after a stop (since v23).** Once the local build is done and the
publish question answered, `release.sh` notes every following step in
`.git/release-state` - a text file of `KEY<TAB>VALUE` lines in `.git` of the
clone (local, never committed or pushed), read by the script but never
executed. If a step fails, the local main, develop, tag and helper branch
stay as they are, and the run ends with the step and two commands:

| Command | Effect |
|---|---|
| `tools/release.sh --resume` | continues at the step where it stopped. The commit is the same, so checks that passed on GitHub stay passed (GitHub binds checks to the commit) and an existing pull request is reused; no new CI run starts unless the checks are still running or red |
| `tools/release.sh --abandon` | before publishing: local main and develop back to the state of origin, tag and remote helper branches deleted, the work branch keeps its commits; after publishing: only the state is forgotten |

The steps of the GitHub variant are: required checks, publish (direct
push), on refusal the merge of the pull request and the tag on GitHub's
merge commit, the release check of the tag, the merge back into develop
when needed, the bit-identity check and the installation; for a feature
without release: required checks and the push of develop. The Forgejo
variant resumes the push and the installation. Before it continues,
`--resume` checks that the working copy is clean and, as long as nothing
is published, that `main` and `develop` on origin and the local main,
develop and tag are where the state says; otherwise it refuses and points
to `--abandon` (parallel work: the new state needs a new run). While a
state exists, a new run is refused with the step it stopped at. A check
that is red because of the code cannot be resumed into green: abandon,
fix, new run - the gates that passed for the new content are taken over
by the check cache. `<tool> update` passes `--resume` and `--abandon` on to
`release.sh` (mediatools: built in its own chat).

**Time measurement.** Every step of the GitHub variant that can take long
prints its duration when it ends, with the clock time: local gates, each
push, registration of the checks, the checks, the merge, the release
check of the tag, the installation and each answer to a question. At the
end of the run - also after a stop - it lists all steps and three sums:
"Total (tool)", "Waiting for answers" and "Total". Only the first is the
duration of the tool: the time a question waits for the person is never
part of a step. Since v22 this also holds for the question of `check.sh`:
`release.sh` exports `RELEASE_WAIT_FILE`, `check.sh` notes there how long
its question waited, and `release.sh` subtracts it from the gates and
lists it as "Answer to: test workers" (session-snap 2.2.1 under v21: the
gates showed 1186 s, of which about 1125 s were the unanswered question).
So the time of a release can be attributed to the machine, to GitHub or
to the person answering, instead of being guessed. A value set before v9 such as `RELEASE_WAIT=90` keeps working;
it now limits the wait for the registration instead of pausing for 90 s.

**At most three tags per push.** GitHub creates no push event when more
than three tags are pushed at once, so no workflow starts for them
(GitHub documentation, "Events that trigger workflows"). When a
repository is recreated or its history is rewritten, push the branches
first and the tags in groups of at most three. `release.sh` pushes one
tag per release and is not affected.

# Update command (`<tool> update`)

One command for users and for the developer. It works in two steps and
asks at most one question.

~~~text
<tool> update
  step 1  newer release on the server?          (everyone)
          compare the installed version with the newest tag vX.Y.Z of
          the repository (git ls-remote, no clone needed)
          newer -> install it into the own venv, check <tool> --version,
                   ask a running long job to switch (chapter 13)
  step 2  patch archive in ~/Downloads?          (developer, needs a clone)
          none  -> done
          found -> result tree (tree=) already in origin/<base>?
                     yes -> "already applied: <branch>", move it to
                            <data>/releases/, no question, no guard
                   show branch, part and message from patch.info, ask once:
                   "<branch> apply and publish as <part>? [y/N]"
          y     -> guard: base branch equals origin and has base_tree
                          (or the listed blob hashes), else stop loudly
                   git switch -c <branch> <base> && git am <patches>
                   guard: result has tree (or the "after" blob hashes)
                   tools/release.sh <part> -m "<message>" --yes
                     (release=none: tools/release.sh --merge-only --yes)
                   move the archive to <data>/releases/ (mv --backup=numbered),
                   after a run without error move stale downloads and
                   old apply scripts there too (nothing is deleted)
~~~

* **Order:** step 1 first, so a patch is always applied on a clone whose
  installed program is current. If a newer release and a patch are both
  present, the release is installed and then the patch is applied.
* **Users** never have a patch and usually no clone; for them `update` is
  only step 1. Without a clone step 2 reports that a clone is needed and
  skips.
* **Who wrote the change does not matter:** own changes go through
  `tools/release.sh` directly, Claude's patches through `<tool> update`;
  both end in the same release script, so every release passes the same
  gates, the same server checks and the same bit-identity check.
* **Several archives:** applied oldest first as long as each guard passes;
  the run ends after the first archive that releases (chapter 10).
* **Applied before (since v24):** an archive whose result tree (`tree=` in
  `patch.info`) is already in the history of `origin/<base>` was applied
  before, by hand or by an earlier run. It gets no question and no guard,
  moves to the releases folder, is reported as `already applied: <branch>`
  and listed as `applied before:` at the end. The check is
  `git log --format=%T origin/<base> | grep -x -- <tree> >/dev/null`
  *without* `grep -q`: with `pipefail` an early exit of grep can end
  `git log` with SIGPIPE and make the check false. An archive without
  `tree=` (only `blob=` lines) counts as applied before when every "after"
  hash is the file on `origin/<base>` (since v25).
* **Moves keep older deliveries (since v24):** every move into the
  releases folder is `mv -v --backup=numbered`, also for used archives; an
  older delivery of the same name stays as `<name>.~1~`, `<name>.~2~`, ...
  (owner's rule: move, never delete). `mv` runs with `LC_ALL=C`, so its
  report is English whatever the language of the system (chapter 2,
  rule 11).
* **Nothing is deleted (since v25):** after a run without error, stale
  downloads (older copies `<name> (1).tar.gz`, old versioned archives) and
  old apply scripts move to the releases folder in the same way. A run that
  stops leaves the download folder as it was, so the same command can be
  started again.
* **Old versioned archives** (`<tool>-hotfix-X.Y.Z-patch.tar.gz`) of
  versions already released are moved away as stale (since v25 to the
  releases folder; before, they were deleted); a newer one is refused
  with a note (the format of releases before the change).
* **A stopped release (since v28):** when `tools/release.sh` stopped
  half-way (its state in `.git/release-state`), no further archive is
  applied: the run prints "STOP: a release stopped in <clone> - no archive
  is applied" and the two commands `<tool> update --resume` (runs
  `tools/release.sh --resume`, then moves the archive to the releases
  folder) and `<tool> update --abandon` (runs `tools/release.sh
  --abandon`; archive and branch stay, a note names `git switch develop &&
  git branch -D <branch>`). Before `tools/release.sh` runs, the update
  notes branch and archive in `.git/apply-release-archive`, so `--resume`
  knows which archive it finishes. The ERR trap names both commands too.
* **The `--yes`** is justified because the one question of `update` has
  already been answered; `tools/release.sh` itself still stops at every
  failed guard, gate or check.

| Part | Status |
|---|---|
| step 1, step 2 as specified, `tools/release.sh --merge-only` | built in mediatools 1.14.0 (`src/mediatools/update/apply-release.sh`, 11 tests); shipped as reference `reference/mediatools-apply-release.sh`; for another tool: replace the tool name, repository URL and package path |
| applied before, `mv --backup=numbered` | built and confirmed in real runs in filetag 0.3.1 and 0.3.2; since v24 also in `reference/mediatools-apply-release.sh` (not yet in mediatools itself) |
| nothing deleted, applied before by blob hashes, `LC_ALL=C` | v25 in `reference/mediatools-apply-release.sh`; not yet in a project |
| `--resume`, `--abandon`, no archive after a stopped release | v28 in `reference/mediatools-apply-release.sh` (4 tests in `tests/test_reference_apply_release.py`); from session-snap |

# Live update of a running process

A long-running command (hours or days) can switch to a newly installed
release **while it runs**, without losing work and without the user
restarting it. mediatools does this for `shrink` (classes `RunControl`,
`SelfRestart`, method `Shrinker` "restart"); it is therefore possible, but
only under the preconditions below. The usual objection "Python cannot
replace its own code at run time" is right for reloading modules in place
(`importlib.reload`, unreliable for classes and objects that already
exist, see source 22) - which is why the pattern does not do that: it
replaces the **whole process image** at a safe point.

## Preconditions

1. **Work in units with stored progress.** The job processes units (files,
   downloads, ...) and records each finished unit durably (database row,
   ledger). A new process that plans again skips everything recorded.
2. **Safe point.** The switch happens only between two units: no unit is
   half done, all files are closed, the result of the last unit is stored.
3. **Installation in place.** `install.sh`/`update` reinstall the release
   into the same venv path. The interpreter path of the running process
   (`sys.executable`) then starts the new code. (A move of the venv, e.g.
   the migration to the XDG layout, breaks this once: the old process keeps
   its old venv; stop it once and start it again.)
4. **No lazy imports in the long run.** Python keeps loaded modules in
   memory, so replacing the files on disk does not disturb the running
   code; but a module imported for the first time after the installation
   would come from the new release and meet old code. The long-running
   path imports what it needs at start.
5. **Compatible stored state.** The new release must read what the old one
   wrote (databases, queue files); format changes need a migration at
   start of the new process. A change that cannot meet this is a `major`.

## Sequence

~~~text
user / update          <tool> reload                running job (PID 4711, release 1.2)
      |                      |                                |
      | install 1.3 in place |                                |
      |--------------------->| write <state>/<job>.restart    |
      |                      |------------------------------->| (keeps working on the current unit)
      |                      |                                | safe point: unit stored
      |                      |                                | probe: python -m <pkg> --version
      |                      |                                |   fails or same version -> answer
      |                      |                                |   "rejected: <reason>", continue
      |                      |   read <state>/<job>.answer    |   newer -> answer "accepted"
      |                      |<-------------------------------|
      |                      |                                | flush stdout/stderr, close log
      |                      |                                | os.execv(sys.executable,
      |                      |                                |   [python, -m, <pkg>, <same args>,
      |                      |                                |    --foreground, -y, --continue-log])
      |                      |                                v
      |                      |                     same PID 4711, release 1.3: plans again,
      |                      |                     skips the stored units, continues the log
~~~

* **Same PID:** `os.execv` loads the new program into the current process;
  on Unix it keeps the process ID (source 19). The PID file, the sleep
  lock, `<tool> attach`, `<tool> stop` and the terminal stay valid.
* **Flush first:** buffered output is not flushed by `exec` (source 19).
* **Arguments:** the same command line plus markers that the job is
  already confirmed and in the background (`--foreground`, `-y`) and
  continues the log (`--continue-log <file>`).
* **Answer channel:** the job writes "accepted ..." or "rejected: <reason>"
  so that `reload`, `update` and `status` can report it; a request the job
  rejects ("release X is already running", "installed release does not
  start") changes nothing.
* **Failure:** if `execv` raises `OSError`, the job reports it and ends
  cleanly; all finished units are stored, a new start continues.
* **Several parallel workers:** check the request also while workers run,
  start no new unit after it, wait until the running units are stored,
  then switch.

## What it does not do

* It does not switch in the middle of a unit; a unit that takes hours
  finishes first.
* It does not reload modules inside the running interpreter.
* A GUI window is not carried over; a GUI simply starts the new release
  on its next start (the menu entry points to the link in
  `~/.local/bin`).
* It applies to POSIX systems; on Windows `exec` behaves differently.

## Second reference: safe restart of a download tool (v28)

A private download tool of the owner (3.22.0) shows the same idea for a tool with a GUI and
detachable download runs: a restart of the GUI does not wait for the
downloads; its own runs are detached (signal, output into a console file)
and the new GUI adopts them; the update plan "as soon as it fits" stops a
run after its current file, installs, notes what to resume and the new GUI
continues it; a stall watch marks a run without progress for 10 minutes.
Projects with long download or conversion runs take this as their model
next to mediatools.

## Applying it to another tool

1. Copy `templates/selfrestart.py` (Appendix F) into the package and set
   the package name; copy its test.
2. Add a request file and an answer file per long command (pattern of
   `RunControl` in mediatools: `<state>/<job>.restart`, answer next to
   it), a `<tool> reload` command that writes the request, and a check of
   the request at every safe point.
3. Let `install.sh`/`<tool> update` call `<tool> reload` after a
   successful installation.
4. Test: a fake installed release that answers `--version`, a request
   before a unit, the switch command line, the rejection for the same
   version and for a failing probe.

# Forks of other people's projects

New in v30. The rest of this handover is written for the owner's own tools.
This chapter says what of it applies when the code belongs to someone else
and the work is meant to go back to them as pull requests. The reference
case is the fork `peddanet/pivot` of `Sigma-studios/pivot` (an Alt+Tab
switcher with live previews for the COSMIC desktop, written in Rust), built
in one session on 2026-12-12; every rule below happened there first.

## When this chapter applies

A fork of a repository the owner does not maintain, where changes are
offered upstream. A fork kept only for private use with no plan to send
anything back is a project of its own and follows the rest of the handover.

## Upstream's rules win

1. Read what upstream asks for before the first change: `CONTRIBUTING`,
   pull request template, code of conduct, the CI workflow, the style of the
   commit history. pivot had none of the documents; binding were its CI
   (`cargo build --locked --release`, `cargo test --locked`,
   `cargo clippy --locked -- -D warnings`, a Nix build) and short English
   commit subjects in the imperative.
2. Nothing of the conventions enters the pull request: no `tools/`, no
   `.githooks/`, no `CHANGELOG.md` of ours, no README section "How this
   project is built", no reformatting of upstream code. A pull request that
   changes upstream's process is rejected for that alone.
3. What still applies, because it concerns only our side: the no-reply
   identity (chapter 3), English in everything we write (rule 1b), the
   wording rule (chapter 10), feature branches with one owner, patch
   archives with `patch.info` (chapter 10), complete command chains with
   loud guards, the privacy and the security check of our own changes.
4. Where a convention contradicts upstream, upstream wins and the
   deviation is written down (see the table of the gates below).

## Layout of the fork

| Item | Value | Why |
|---|---|---|
| Clone | `~/Projects/<repo>` | chapter 2 |
| `origin` | the fork, **SSH address** (`git@github.com:peddanet/<repo>.git`) | an HTTPS remote asks for user name and password on push, which GitHub refuses |
| `upstream` | the original, HTTPS, push disabled: `git remote set-url --push upstream DISABLED` | nothing can be pushed there by mistake |
| Identity | `peddanet` / `2825623+peddanet@users.noreply.github.com`, set in the clone | chapter 3 |
| Feature branch | `feature/<name>` from `upstream/main` | the pull request compares with upstream's branch |
| Independent fix | `hotfix/<name>` from `upstream/main`, its own small pull request | a security update must not wait for a feature discussion |
| Gates | orphan branch `tooling/gates`, worktree `~/Projects/<repo>-gates` | shares no history with upstream, so it can never enter a pull request; versioned in the fork |
| Hook | `git config core.hooksPath ~/Projects/<repo>-gates/hooks` (clone only) | every push runs the gates |

Fork settings, once, normal user, with `gh` logged in:

~~~bash
gh api --silent -X PATCH repos/peddanet/<repo> \
    -F allow_merge_commit=true -F allow_squash_merge=false -F allow_rebase_merge=false \
    -F delete_branch_on_merge=true -F has_issues=true && \
gh api --silent -X PUT repos/peddanet/<repo>/actions/permissions \
    -F enabled=true -f allowed_actions=all
~~~

GitHub switches Actions off in a new fork. Enable them before the first
push, otherwise upstream's CI does not run for it. No branch protection on
the fork's `main`: it follows upstream and protection would block that.

## Private gates on an orphan branch

Templates: `templates/fork/check.sh`, `templates/fork/fork_privacy_scan.py`
(copied as `privacy_scan.py`), `templates/fork/own_gates.py` (since v31),
`templates/fork/pre-push.sh` (copied as `hooks/pre-push`), plus
`tools/output.sh` byte for byte. Only the project block of `check.sh` is
edited (`UPSTREAM_REF`, `TOOL`, `MARKER`, `UPSTREAM_CHECKS`, `TESTS`,
`TOOLCHAIN`, `COVERAGE_NOTE`) and, for a language other than Rust, the
commands in `run_gate`, which are always upstream's own CI commands.
Setup, normal user:

~~~bash
b=~/Projects/dev-conventions && \
g=~/Projects/<repo>-gates && \
cd ~/Projects/<repo> && \
git worktree add --orphan -b tooling/gates "$g" && \
cp "$b"/templates/fork/check.sh "$g"/ && \
cp "$b"/templates/fork/fork_privacy_scan.py "$g"/privacy_scan.py && \
cp "$b"/templates/fork/own_gates.py "$g"/ && \
cp "$b"/tools/output.sh "$g"/ && \
mkdir -p "$g"/hooks && \
cp "$b"/templates/fork/pre-push.sh "$g"/hooks/pre-push && \
printf '%s\n' '__pycache__/' '*.pyc' '.venv/' > "$g"/.gitignore && \
git -C "$g" add -A && \
git -C "$g" commit -m "Private quality gates for this fork" && \
git config core.hooksPath "$g"/hooks
~~~

`git worktree add --orphan` needs git 2.42 or newer. `check.sh` always
checks the main worktree (the clone), whichever worktree pushes, and drops
`GIT_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE` and `GIT_PREFIX` first: a hook
inherits them from the push, and they override every `git -C <path>`.

## The seven gates in a fork

| Gate | In a fork | Deviation from chapter 5 and the reason |
|---|---|---|
| privacy | `privacy_scan.py --tool <tool> --own-since upstream/main` | only our own work, see below |
| shell | shellcheck of upstream's scripts and of the gates branch | none |
| format | `git diff --check` of our changes (whitespace errors) | upstream's formatter rules, not ours; pivot was not formatted with rustfmt (157 differences on `main`), so a format gate would have rewritten upstream's code |
| lint | upstream's linter at upstream's level (`cargo clippy --locked --all-targets -- -D warnings`) | `--all-targets` is stricter than upstream's CI and still passes |
| types | the compiler (`cargo build --locked --release`) | Rust has no separate type checker |
| security | `cargo audit` (RustSec), new advisories only | see below |
| tests | upstream's test command | branch coverage of 90 % is not measured: most of pivot drives a Wayland compositor and runs only under one; the logic we added (layout, configuration) got unit tests |

The check cache of chapter 5 applies; its key also holds the commit of the
gates branch and the value of `UPSTREAM_CHECKS`, so new gates run once in
full.

## Upstream without checks of its own (v31)

When upstream has no CI, no linter and no tests, there are no rules of
theirs to follow for code and style. Then our gates of chapter 5 apply, but
only to our own lines; upstream's code is never reformatted and its findings
never stop our push. In the project block of `check.sh`:
`UPSTREAM_CHECKS=no` and, if the project or our change has tests, the test
command in `TESTS` (for example `TESTS=(python3 -m pytest -q)`).

| Gate | With `UPSTREAM_CHECKS=no` |
|---|---|
| privacy | unchanged: own changes, shared and project lists, wording rule |
| shell | shellcheck of our changed scripts (`own_gates.py shell`), the gates branch in full |
| format | `git diff --check`, then pycodestyle with line length 120 on our lines |
| lint | pylint with line length 120 on our lines; `import-error` off, the fork's dependencies need not be installed |
| types | mypy on our lines (`--ignore-missing-imports`, `--follow-imports=silent`) |
| security | bandit on our lines |
| tests | the command in `TESTS`; without one the gate is skipped and says "the project has no tests" |

`own_gates.py <gate>` takes the files we changed since the merge base with
`UPSTREAM_REF` (untracked new files included), runs the checker on them and
counts only the findings in the lines we added. A file we created consists
of added lines only, so it is checked in full; in a file of upstream's,
their lines are counted in the result line ("2 in upstream's lines not
counted") but never fail. A missing checker fails the gate (exit 2) with
the command that installs it, and so does a checker that stopped before it
had checked the files, for example at a configuration file of upstream that
names a missing plugin (since v34; until v33 this passed as "no finding"):
the gate shows the checker's own output. The checkers come from the `PATH` or from a
venv of the gates branch, which `check.sh` puts first when it exists:

~~~bash
python3 -m venv ~/Projects/<repo>-gates/.venv && \
~/Projects/<repo>-gates/.venv/bin/pip install pycodestyle pylint mypy bandit
~~~

Coverage is not measured: a threshold over upstream's untested code would
judge their work, not ours. `TOOLCHAIN` names the command whose version
goes into the cache key (`(python3 --version)` for a Python project).

## Privacy in a fork

- **Lists (bundle v29):** the shared lists in `~/.config/dev-conventions/privacy/`
  plus the project's own in `~/.config/<tool>/privacy/` (`--tool <tool>`),
  never the lists of other tools. The bundle's own scan reads all of them
  because the bundle describes every project; a project does not.
- **Files:** only what we add. `--own-since upstream/main` scans the lines
  added since the merge base (working tree included, line numbers kept),
  and new or changed binary files whole. Upstream's files, screenshots and
  history are theirs to publish.
- **Messages and identities:** only of the commits upstream does not have.
  Upstream's authors use real addresses; ours must be no-reply.
- **Orphan branch:** it has no merge base with upstream; the scan says so and
  reads every file of it.
- **Wording rule (chapter 10):** our lines use start/end, first/last,
  upper/lower, head/tail. Since v31 the scan checks it: a bare ambiguous
  word in a line we added or in our commit message is a finding, like a
  private term. Upstream's code (pivot's layer anchors) is not ours to
  change and is not checked.

## Security: new versus inherited advisories

`cargo audit` compares `Cargo.lock` with the RustSec database. Upstream's lock
file may already carry advisories; failing on those would block every push
for something the fork did not cause. The gate reads the advisory IDs of
our `Cargo.lock` and of `upstream/main:Cargo.lock`: a new one fails, an
inherited one is printed as a yellow `!` note. `cargo audit` exits 1 when
it finds something, so its JSON is read with the exit code ignored, and a
missing or broken report still fails (`json_report`, below). An inherited
advisory with a fix becomes its own small pull request (pivot: serde_json
1.0.154 to 1.0.157, three advisories, only `Cargo.lock` changed).
`cargo install cargo-audit --locked` compiles once, about two minutes;
say so before a chain installs it.

**Reading the report (since v34).** `json_report KEY COMMAND...` in
`check.sh` runs a command and prints the one JSON document that has the
toplevel key `KEY`, whatever log lines stand around it. Without one it fails
and shows the first lines of standard output and standard error. It knows
nothing about Rust: for another language only the command, the key and the
line that takes the IDs out of the report change.

| Language | Report | State in the bundle |
|---|---|---|
| Rust | `cargo audit --json`, key `vulnerabilities` | `advisory_ids` in `check.sh` |
| Python | output of pycodestyle, pylint, mypy, bandit | `own_gates.py`; exit codes per checker in `COMPLETE` |
| C# | `dotnet list package --vulnerable --format json` (source 55), key `projects` | no gate in the bundle yet; the first C# fork adds it with `json_report` and a test against the real output |

**`cargo audit` and CA certificates.** `cargo audit` writes log warnings to
standard output, into its JSON report (checked with 0.23.0);
`2>/dev/null` does not remove them. A typical cause is a CA certificate in
the system store that only root can read: programs that read the collected
file `ca-certificates.crt` do not notice, `cargo audit` reads the
certificates one by one. Since v34 the gate passes all the same, but the
certificate is still not used by such programs. Certificates are public, so
install your own CA readable for everyone (`sudo`: the folder and the store
belong to root):

~~~bash
sudo install -m 0644 <ca>.crt /usr/local/share/ca-certificates/ && \
sudo update-ca-certificates
~~~

An existing one is made readable after checking that the file holds no
private key; the chain stops when it does:

~~~bash
f=/usr/local/share/ca-certificates/<ca>.crt && \
sudo test -f "$f" && \
{ ! sudo grep -q "PRIVATE KEY" "$f" || { echo "STOP: $f holds a private key" >&2; false; }; } && \
sudo chmod 0644 "$f"
~~~

The raw output of the tool, as the gate sees it:

~~~bash
cargo audit --json --file Cargo.lock 2>/dev/null | head -c 600
~~~

## Deliveries from Claude

| What | Form | Guard |
|---|---|---|
| Commits for a feature or fix branch | patch archive (chapter 10), `patch.info` with `base=upstream/main` or `base=origin/<branch>` | tree hash of the base and of the result |
| The gates branch | `git bundle` of `tooling/gates`, later ones incremental (`<old>..tooling/gates`) | tree hash after `git merge --ff-only FETCH_HEAD` |
| Texts for upstream (issue, pull request) | Markdown files in the archive | read by the owner before `gh ... --body-file` |

Publishing upstream is visible to others; Claude prepares it, the owner
runs it:

~~~bash
gh pr create --repo <owner>/<repo> --base main --head peddanet:<branch> \
    --title "<title>" --body-file <file> && \
gh issue create --repo <owner>/<repo> --title "<title>" --body-file <file>
~~~

## Contributing upstream

1. Build on the fork first, so the question to upstream comes with a
   working branch to look at.
2. Open an issue that describes each change, how it was tested (and what
   was not: pivot's touch screen path, no hardware), which defaults change
   for everyone, and asks one PR or several.
3. Independent fixes (security updates, typos) go as their own small
   pull request at once.
4. The feature pull request follows the answer in the issue. Behaviour that
   changes for every user (pivot: what releasing Alt does) is an option
   whose default is upstream's current behaviour.

## Reference: the pivot fork

| Step | Result |
|---|---|
| Analysis | grid grew past the screen edge after `min_thumbnail_height`; `wl_keyboard.repeat_info` ignored, so a held Tab stepped once; no `wl_touch` |
| Feature branch, 4 commits | rows scroll with a draggable scrollbar and follow the selection; client-side key repeat that speeds up after one second; option `keep_open` (`never` default, `when-shown`, `always`); touch; wording of our lines |
| Gates branch, 4 commits | the templates of this chapter; v1 scanned all of upstream, v2 only own changes, v3 the lists of bundle v29, v4 the hook fix |
| Hotfix branch | `serde_json` 1.0.157, own pull request |
| Issue | four features, test status, three questions on defaults and splitting |

## Lessons from the pivot fork

| Incident | Cause | Rule |
|---|---|---|
| `git push` asked for user name and password | Claude's delivery script added `origin` as an HTTPS address; the fork had been set up with an SSH key before | forks get SSH remotes; check the previous setup in the chat history before writing remotes |
| The first privacy run had 21 findings, none ours | the scan read every file of upstream (its screenshots) and the lists of every tool | fork scan: own changes only, shared and project lists only (bundle v29) |
| The security gate failed on the first run | upstream's lock file already had three advisories | new advisories fail, inherited ones are notes and become their own pull request |
| The gate stopped without a result line | `cargo audit` exits 1 when it finds something; with `pipefail` the reading of its JSON failed too | read the report with the exit code ignored; fail through the parser |
| The security gate failed with `JSONDecodeError: Extra data` | `cargo audit` wrote a log warning about an unreadable CA certificate before its JSON report; the line starts with the year, which is valid JSON by itself | `json_report` looks for the report and shows the raw output when there is none; own CA certificates are installed with mode 0644 (v34) |
| Two gates could have passed although their first step failed | inside `run_gate ... \|\| code=$?` `set -e` does not act | every step in a gate function returns on failure itself (`\|\| return`) |
| Pushing the gates branch failed in the privacy gate with a missing file | the pre-push hook inherits `GIT_DIR` of the pushing worktree, which overrode `git -C <clone>` | `check.sh` unsets the git variables of the calling hook; the test pushes through the real hook |
| A `.pyc` file was committed to the gates branch | a syntax check with `py_compile` and `git add -A` without `.gitignore` (the lesson of v17 again) | `.gitignore` in every branch Claude creates, `PYTHONDONTWRITEBYTECODE=1`, list the files of a commit before delivering |
| Claude built the gates after bundle v28 while the repository already had v29 | the account skill still described v28 | step 0 of every chat: fetch the newest tag and compare it with the skill (chapter 10) |

# Design and architecture

New in v32. Chapters 2 to 14 say where files live and how a change travels
from a branch to a release; this chapter says how the code itself is cut.
The aim: a change stays local, a module can be tested alone, and what users
and scripts rely on does not break. Two limits of the aim are part of the
rule. An architecture is an assumption about which decisions will change;
when the assumption proves wrong, it is corrected with a decision record
(15.7), not defended. And only published interfaces are frozen - internal
ones must stay changeable, or an early wrong abstraction is cemented
(sources 51, 52).

## Published interfaces

Published is everything a user, a script or another tool relies on:

* command-line options and arguments, exit codes;
* the formats of config, state and log files, of `patch.info`,
  `install.conf` and `release.conf`;
* the names that can be imported from the package's `__init__.py`.

Published interfaces are defined before the implementation and are only
extended in a compatible way. A breaking change is `major` (chapter 4), and
a new release reads the state and config files of the old one (the
precondition of the live update, chapter 13). Everything else is internal
and may change as long as the tests of the module pass.

## Module boundaries

Each module hides one design decision - a file format, an external
program, a storage, a protocol (information hiding, source 51). Other
modules use only its public names; names with a leading underscore are
private. No module reads or writes the files or data structures of another
module directly.

## Dependency direction

Core logic does not import the command line, the GUI, the file system
layout, the network or the keyring. Input and output live in thin outer
modules that call the core. There are no import cycles.

## Testability by design

Every module can be tested alone. Clock, file system paths, subprocesses,
network and keyring are passed in or can be replaced (parameter, fixture,
fake backend as in chapter 2, rule 14); there is no hidden global state.
The isolation rules of chapter 5 (tests never touch the real desktop,
bounded waits) follow from this.

## Interface first

A new module starts with its signatures, its docstrings and the tests of
its contract; the implementation follows. The tests of the contract are
written against the public names only.

## Design metrics

A rule without a gate of its own: the gate `lint` already demands pylint
10.00/10, and pylint's design checker counts with these defaults (checked
with pylint 4.2.0, source 53):

| Limit | pylint option | Default |
|---|---|---|
| branches per function | `max-branches` | 12 |
| statements per function | `max-statements` | 50 |
| arguments per function | `max-args` | 5 |
| local variables per function | `max-locals` | 15 |
| return statements per function | `max-returns` | 6 |
| attributes per class | `max-attributes` | 7 |

The limits are never raised in `pyproject.toml`. An exception applies to
one function or class, never to a whole file, and carries its reason in
the same line (`# pylint: disable=<message>  # <reason>`); an exception
without a reason that existed before v32 gets one when its file is next
changed.

## Architecture decisions

Every load-bearing decision gets a short record
`docs/decisions/NNNN-<subject>.md` with four parts: context, decision,
consequences, alternatives not chosen (source 54). A record is never
rewritten; a later decision gets a new record that names the one it
replaces.

## Changes to existing, tested modules

A later change must not knock down what an earlier, tested change built.
A module whose tests pass is therefore changed only after these steps, in
this order - by the owner and by Claude alike:

1. **Discussion before any code:** why the change is needed, which
   published and internal interfaces it touches, which alternative leaves
   the module untouched (a new module, an extension, an adapter), what can
   break. The owner decides.
2. **Limited scope:** the agreed files and functions are listed; nothing
   else in the module is touched. No refactoring, renaming or reformatting
   on the way; further findings are proposals.
3. **Existing tests stay unchanged and pass.** Changing or removing an
   existing test is an item of its own with its own reason and needs the
   owner's agreement; new behaviour gets new tests.
4. **Review:** the delivery names every touched existing module and the
   reason; the owner reviews it with `tools/review.sh` before the merge
   (chapter 8; `REVIEW=gate`, chapter 7, for such a change).

# Documentation in step with the code

New in v33. The documentation of a commit belongs to the code of that
commit, and a test proves it. The rule "documentation changes together with
the code" had stood without a check, so it held only as long as somebody
remembered it: in mediatools the manuals were brought up to date by a
release of their own, and in session-snap four releases (2.3.2 to 2.4.1)
changed behaviour, added a module and a configuration key without a change
below `docs/`.

## The checks

Every project has `tests/test_docs_current.py`. It runs in the gate `tests`
- locally, in the pre-push hook, in `tools/release.sh` and in CI - and fails
while one of these does not hold:

| Check | Holds when |
|----|----------------|
| `generated` | every file a generator writes from the code (API reference, class diagrams) equals what the generator writes now |
| `names` | every module, public class, command and option shown by the help is named in the document that is the reference for its kind |
| `keys` | every key of the configuration sample (which equals the built-in template, chapter 2, rule 10) stands as code in the user guide: `` `key` ``, `key =` or `[section] key` |
| `images` | every diagram source was rendered to its image in its present form (manifest of source hashes) |
| `pdf` | every committed PDF was built from the committed Markdown and images (hash of the sources in its subject field, as for this handover since v29) |
| `titles` | no release number and no date in the title block of a document that follows every release |
| `links` | every relative link and anchor in `docs/*.md` and `README.md` resolves |
| `change` | every announced change touches the documentation and says whether it holds a decision (next section) |

The checks compare names, files and hashes. **Whether a sentence still
describes the behaviour stays a matter of the review**: a README that calls
the user interface German after it became English passes them all.

A finding is one line that names the file and what to do. It is closed by
updating the documentation, never by weakening the test or by an exemption.
A reference that is configured but cannot be checked (document, sample or
command line missing) is a finding too: a check must not pass because its
input is missing (chapter 5).

## The rule about a change

The state of a commit cannot show that something was forgotten when no new
name is involved. The check `change` therefore looks at each change since
the newest release tag: every merge into the integration branch, and the
present branch including what is not committed yet. When a change adds lines
under `### Added` or `### Changed` of `CHANGELOG.md`, it must

1. change at least one file below `docs/` or `README.md`, and
2. say whether it holds a load-bearing decision (chapter 15): add a record
   `docs/decisions/NNNN-<subject>.md` or name an existing one.

Exceptions and named records are comments in `CHANGELOG.md`, on a line of
their own below the entry; `none` needs a reason:

~~~text
### Changed

- The cache is written in one step.
<!-- docs: none - internal, nothing a reader sees -->
<!-- decision: none - follows record 0003 -->
~~~

`<!-- decision: 0007 -->` names a record that must exist. The comments are
invisible in the rendered changelog and visible in the review. A line under
`### Fixed` asks for nothing: a fix restores what the documentation already
says. When it changes what the documentation says, it belongs under
`### Changed`. A forgotten answer can be given by a later change that has
no entry of its own. Changes made before the check was in the repository are
not looked at.

The patch archive repeats both answers for the reader (`docs`, `decision` in
`patch.info`, chapter 10); the check does not read them, because
`patch.info` never enters the repository.

The check needs the history since the last tag: CI checks out with
`fetch-depth: 0` (as `templates/ci.yml` does), and a shallow clone fails
instead of passing.

## A test and no eighth gate

`docs/decisions/0001-documentation-check-as-test.md` of the bundle holds
the decision. In short: the gate `tests` runs everywhere a gate `docs`
would run, so it blocks the same releases, and `check.sh`, the CI workflow
(one step per gate) and every text about seven gates stay as they are.

## The files

| File in the project | From the bundle | Content |
|---------------|-----------------|-----------------|
| `tools/docs_project.py` | `templates/docs_project.py` | **edited per project**: package, documents, reference per kind of name, command line, generators |
| `tools/docs_state.py` | `templates/docs_state.py` | the checks and their command line; byte for byte |
| `tools/docs_names.py`, `tools/docs_links.py`, `tools/docs_change.py` | same names in `templates/` | names and keys, links, the rule about a change; byte for byte |
| `tools/build_docs.sh` | `templates/build_docs.sh` | brings generated files, images and PDFs up to date; byte for byte |
| `tests/test_docs_current.py` | `templates/test_docs_current.py` | one test per check; byte for byte |
| `tools/docs.sha256` | `manifests/docs.sha256` | the byte-identical files; check with `sha256sum -c tools/docs.sha256` |

The manifest is separate from `tools/bundle.sha256`, so a project that has
not adopted this chapter yet is not told that files are missing, and the
plugin `bundle_tests` never skips `test_docs_current.py`.

`tools/build_docs.sh` touches only what changed; a second run changes no
file. `--check` lists what is outdated without changing anything, `--all`
renders and builds everything again. pandoc, xelatex, mmdc and rsvg-convert
are needed only there and only when there is something to build, never by
the test, so CI needs no further package.

What a project decides in `tools/docs_project.py`:

* **References.** Which document must name the modules, classes, commands,
  options and keys (default: `docs/developer.md` for the first two,
  `docs/user.md` for the rest). An empty string switches a kind off for a
  project that has no such document; a tool whose only document is the
  README names `README.md` for commands and options.
* **Classes.** `public` by default, because a leading underscore means
  internal (chapter 15); `all` where the developer documentation describes
  private classes too (mediatools).
* **Living and dated documents.** A living document follows every release
  and is listed in `LIVING`. A dated one (a measurement report, a guide for
  one release) says in its title which state it describes; only its PDF and
  its links are checked.
* **Command line.** An `argparse` parser, or for a shell tool the text of its
  `--help`, from which the options are read.

A project without generators, diagrams or PDFs leaves those lists empty; the
checks then have nothing to compare. Forks of other people's projects follow
upstream's rules (chapter 14) and get none of this.

## What generators and builds must respect

Measured with mediatools 1.32.3 (33 images, 4 PDFs):

1. **Independent of the Python version.** The same generator wrote 330 more
   lines under Python 3.14 than under 3.12 (`__replace__`,
   `__annotate_func__`, another position of `__hash__`). Written methods
   come first in source order, methods without source in a fixed order,
   members that only newer interpreters add are left out.
2. **Independent of the release.** A default that equals the package version
   is written as `__version__`; otherwise the release commit itself breaks
   the check. For the same reason nothing in a checked file may change
   through `tools/release.sh`.
3. **A generator returns its text without writing it** (`generated()` in
   `tools/docs_project.py`); the check compares, the build script writes.
4. **Images are compared by their source, not by their bytes.** 7 of 33
   diagrams rendered again from unchanged sources differed in a few thousand
   pixels. `sources.sha256` next to the images records what each was
   rendered from.
5. **Options of the PDF build belong into the front matter** (fonts,
   geometry); the few that pandoc takes only on the command line stand in
   `PANDOC` and are part of the stamp.
6. **The check imports the package.** When an import fails, the test fails;
   it never skips itself.

The bundle itself is the special case "one document, no generator" of this
rule: `docs/build-pdf.sh` builds its handover PDF and the test
`test_handover_pdf.py` checks it. The title keeps its version, because this
document is the release. `tests/test_docs_templates.py` tests the templates on an invented
project and holds the links of the bundle to the same check.

mediatools is also the model for a change by chapter 15: the check went into
new modules, and the tested generator got only the change that makes its
output reproducible.

# Appendix A - `tools/release.sh` (generic)

Copy to `tools/release.sh`, `chmod +x`. Requires `tools/same-code.sh`,
`tools/check.sh`, an `install.sh` that accepts a tag, and a `pyproject.toml`
with `name = "..."` and `version = { attr = "<package>.__version__" }`.
Tested with the 16 tool tests of the Forgejo reference project (`tests/test_tools.py`).

~~~{.bash .long}
#!/usr/bin/env bash
# release.sh - integrate a branch and publish releases of this project (git-flow).
#
# Generic for Python projects with a src layout whose pyproject.toml reads
# the version from the package (version = { attr = "<pkg>.__version__" }).
#
# Usage:  tools/release.sh [patch|minor|major] [-m MESSAGE] [--yes]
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
#   4. commits, merges into main with the message "<tool> X.Y.Z:
#      <release message>" and tags vX.Y.Z with the same annotation,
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
#   -h, --help         this text
#
# Nothing leaves the machine before a push question is answered with y. If
# a step fails, the script stops and prints how to undo the local changes.
#
# Runs as a normal user; needs git with stored Forgejo credentials.
# CHECK_CMD replaces tools/check.sh, INSTALL_CMD replaces ./install.sh
# (used by the tests).
set -euo pipefail

cd "$(git rev-parse --show-toplevel)"
TOOL="$(sed -n 's/^name = "\(.*\)"/\1/p' pyproject.toml | head -n 1)"
attr='s/^version = { *attr = "\([A-Za-z0-9_]*\)\.__version__" *}/\1/p'
PKG="$(sed -n "$attr" pyproject.toml | head -n 1)"
INIT="src/$PKG/__init__.py"
CHANGELOG="CHANGELOG.md"
CHECK_CMD="${CHECK_CMD:-tools/check.sh}"
INSTALL_CMD="${INSTALL_CMD:-./install.sh}"

die() { echo "release.sh: $*" >&2; exit 1; }
tree() { git rev-parse "$1^{tree}"; }

[[ -n "$TOOL" && -n "$PKG" && -f "$INIT" ]] \
    || die "pyproject.toml must name the project and read the version from src/<pkg>/__init__.py"
[[ -x tools/same-code.sh ]] || die "tools/same-code.sh is missing"

# ask QUESTION - succeeds for y/Y (also j/J); --yes answers yes, end of input no.
ask() {
    local answer=""
    if $YES; then echo "$1 [y/N] y"; return 0; fi
    read -r -p "$1 [y/N] " answer || answer=""
    [[ "$answer" =~ ^[jJyY]$ ]]
}

# --- options -----------------------------------------------------------------
PART="" MESSAGE="" YES=false
while (($#)); do
    case "$1" in
        patch|minor|major) PART="$1" ;;
        -m|--message) (($# >= 2)) || die "-m needs a text"; MESSAGE="$2"; shift ;;
        -y|--yes) YES=true ;;
        -h|--help) awk 'NR > 1 && /^#/ { sub(/^# ?/, ""); print; next } NR > 1 { exit }' "$0"
                   exit 0 ;;
        *) die "usage: tools/release.sh [patch|minor|major] [-m MESSAGE] [--yes]" ;;
    esac
    shift
done
if $YES && [[ -z "$MESSAGE" ]]; then die "--yes needs the release message: -m \"...\""; fi

# --- starting point ------------------------------------------------------------
[[ -z "$(git status --porcelain)" ]] || die "uncommitted changes - commit or stash them first"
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
    echo "Feature $BRANCH: rebase onto develop"
    if ! git rebase --quiet develop; then
        git rebase --abort
        die "rebase of $BRANCH onto develop has conflicts - nothing changed; resolve with:
  git rebase develop   (fix the files, git add ..., git rebase --continue)
and start tools/release.sh again"
    fi
    $CHECK_CMD || die "quality gates failed on $BRANCH - develop is unchanged"
    git switch --quiet develop
    git merge --quiet --no-ff "$BRANCH" -m "Merge $BRANCH into develop"
    echo "$BRANCH is merged into develop (locally)."
    if [[ -z "$PART" ]] && ! ask "Build the release now?"; then
        if ask "Push develop to origin?"; then
            git push origin develop
        else
            echo "Not pushed. Later with: git push origin develop"
            echo "Discard the merge with: $UNDO_DEVELOP"
        fi
        echo "Delete the feature branch with: git branch -d $BRANCH"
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
    read -r -p "Release message (one line): " MESSAGE || MESSAGE=""
fi
[[ -n "${MESSAGE//[[:space:]]/}" ]] || die "the release message is empty"
SUBJECT="$TOOL $VERSION: $MESSAGE"
echo "Release: $LAST -> $TAG from $BRANCH - $MESSAGE"

sed -i "s/^__version__ = .*/__version__ = \"$VERSION\"/" "$INIT"
sed -i "0,/^## \[Unreleased\]$/s//## [Unreleased]\n\n## [$VERSION] - $(date +%F)/" "$CHANGELOG"
if ! $CHECK_CMD; then
    git checkout -- "$INIT" "$CHANGELOG"
    die "quality gates failed - nothing was released; develop and main are as before
(a feature merged just now stays in develop; undo it with: $UNDO_DEVELOP)"
fi

# --- release: commit, main, tag, develop -----------------------------------------
git commit --quiet -am "$TOOL $VERSION"
git switch --quiet main
git merge --quiet --no-ff "$BRANCH" -m "$SUBJECT"
git tag -a "$TAG" -m "$SUBJECT"
UNDO="git tag -d $TAG && git switch main && git reset --hard origin/main && $UNDO_DEVELOP"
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
    echo "develop also holds the features that are not released yet."
fi

# --- push and install ------------------------------------------------------------
echo
if ! ask "Push main, develop and $TAG to origin?"; then
    echo "Not pushed. Later with: git push origin main develop $TAG"
    echo "Discard everything with: $UNDO"
    exit 0
fi
git push origin main develop "$TAG"
echo "Done: $TAG is on origin."
[[ "$BRANCH" == develop ]] || echo "Delete the hotfix branch with: git branch -d $BRANCH"
if ask "Install $TAG now (./install.sh $TAG)?"; then
    $INSTALL_CMD "$TAG"
    "$HOME/.local/bin/$TOOL" --version \
        || echo "Warning: $HOME/.local/bin/$TOOL --version failed" >&2
else
    echo "Install later with: ./install.sh $TAG"
fi
~~~

# Appendix B - `tools/same-code.sh`

~~~{.bash .long}
#!/usr/bin/env bash
# same-code.sh - do two or more git refs contain bit-identical code?
#
# Compares the tree hashes of the given branches, tags or commits. A tree
# hash is git's fingerprint over all file names and contents; equal tree
# hashes mean identical code, even if the commit hashes differ (merge
# commits have their own hashes).
#
# Usage:  tools/same-code.sh main develop            -> YES / NO
#         tools/same-code.sh main develop v1.1.1
#
# Exit code 0: all identical (YES), 1: different (NO), 2: usage error.
# Runs as a normal user and only reads the repository.
set -euo pipefail

if (( $# < 2 )); then
    echo "usage: tools/same-code.sh REF REF [REF ...]" >&2
    exit 2
fi

first=""
same=1
for ref in "$@"; do
    tree="$(git rev-parse --verify --quiet "$ref^{tree}")" \
        || { echo "unknown ref: $ref" >&2; exit 2; }
    printf '%-24s %s\n' "$ref" "$tree"
    if [[ -z "$first" ]]; then
        first="$tree"
    elif [[ "$tree" != "$first" ]]; then
        same=0
    fi
done

if (( same )); then
    echo "Bit-identical: YES"
    exit 0
fi
echo "Bit-identical: NO - differences to $1:"
for ref in "${@:2}"; do
    git diff --stat "$1" "$ref" | while IFS= read -r line; do
        printf '  [%s] %s\n' "$ref" "$line"
    done
done
exit 1
~~~

# Appendix C - Migration checklist for an existing project

1. Send the tree hash / source archive to Claude (chapter 10).
2. Version: move it into `src/<package>/__init__.py`, make `pyproject.toml`
   read it, remove any `VERSION` file.
3. Paths: replace own data directories (e.g. `~/scripts/<tool>.d`) by the
   XDG layout; add a one-time move of old files (never overwrite, report).
4. `install.sh`: venv to `~/.local/share/<tool>/venv`, link to
   `~/.local/bin/<tool>`, accept a tag argument, remove the old venv and
   link.
5. Privacy lists to `~/.config/<tool>/privacy/`; the privacy gate refuses
   to run while an old configuration exists.
6. Add `tools/release.sh` and `tools/same-code.sh` (Appendices A and B) and
   their tests.
7. CHANGELOG with `## [Unreleased]`; CONTRIBUTING with the branch table and
   the release procedure of chapter 7.
8. Commit all of it on `feature/conventions`, run `tools/release.sh` there
   and answer `y`, part `minor`.
9. Check `tools/same-code.sh main develop vX.Y.Z` and
   `~/.local/bin/<tool> --version`.
10. `install.sh`: a running process of the tool keeps the old venv; remove
    the old venv only when no process runs from it, otherwise say so and
    remove it on the next run. Rewrite files the tool generated with the
    old program path (menu entry, systemd units) to the new link.
11. `<tool> update` in two steps (chapter 12); the update script of the
    project applies patch archives with `patch.info` (chapter 10).
12. Long-running commands: live update by self-restart (chapter 13,
    template in Appendix F), if the tool works in units with stored
    progress.
13. The step that installs the conventions (this list) is delivered once
    more in the format the installed `update` understands; from the next
    change on the new format applies.
14. `tools/check.sh`: gate `shell` (shellcheck over all shell scripts),
    CI installs `shellcheck`; venv block (Appendix F) after the `cd` to the
    project root; `.venv/` in `.gitignore`.
15. GitHub projects: `tools/release.sh` from `tools/github/release.sh`,
    `tools/same-code.sh`, optionally `tools/after-install.sh`.
16. Repository completeness (chapter 2, rule 10): run-time files that are
    only generated or embedded in code become files of the package;
    samples of every local file in `examples/`; a test per sample; the
    table "local files of a developer" in `CONTRIBUTING.md`; the social
    preview with its source in `docs/images/`. Reference: session-snap
    2.1.1 (`examples/`, `src/session_snap/data/`, test T59d).
17. `tools/check.sh`: check cache from `templates/check-cache.sh` (chapter
    5); `.git/checked-trees` needs no `.gitignore` entry, it lies inside
    `.git`.
18. Privacy scan: fails without local terms (exit 2, skipped only with
    `CI=true`) and checks identities with the no-reply rule; reference
    `tools/privacy_scan.py` of session-snap 2.1.3 with its tests.
19. Git identity of the clone and the global one set to the no-reply
    address (chapter 3); check the history once with the scan.
20. Tests isolated from the real desktop and session; bounded waits for
    child processes (chapter 5).
21. A repository that is recreated: push branches first, then tags in
    groups of at most three (chapter 11).
22. GitHub projects: `tools/release.sh` and `tests/test_release_tools.py`
    from bundle v9 (polling and time measurement); remove a fixed
    `RELEASE_WAIT` from own instructions or aliases, the default is
    meant to stay.
23. Everything in English (chapter 2, rule 11): take `tools/release.sh`,
    `tools/same-code.sh` and their tests from bundle v10; translate the
    project's own German dialogs, messages, documentation and comments;
    adjust tests that compare German output.
24. `tools/review.sh` and `tests/test_review.py` from bundle v10 into the
    project; review with `tools/review.sh <base> <branch>`.
25. Line length 120 (chapter 5): `--max-line-length=120` for pycodestyle
    in `tools/check.sh`, `[tool.pylint.format] max-line-length = 120` in
    `pyproject.toml`; the CI calls `check.sh` and follows.
26. GitHub projects: `tools/release.sh` and `tests/test_release_tools.py`
    from bundle v12 (retries of `gh pr create` and `gh pr merge`, bounded
    waits in the tests); `templates/check-cache.sh` block 1 from v12 in
    `tools/check.sh` (works without `.git`).
27. Console output like `templates/output-demo.sh` (chapter 2, rule 12):
    `check.sh`, `release.sh` and the update command print block titles,
    numbered stages and PASS/FAIL/SKIP lines; colours by the rule there;
    log files plain.
28. `templates/output.sh` copied as `tools/output.sh`; scripts that print
    steps source it (`source "$(dirname "${BASH_SOURCE[0]}")/output.sh"`).
29. Bundle v15: `tools/check.sh` from `templates/check.sh` (keep the
    project's own gate commands and the check cache), `tools/pytest_progress.py`
    loaded from `tests/conftest.py`, GitHub projects `.github/workflows/ci.yml`
    from `templates/ci.yml` (one step per gate) and `tools/release.sh` with
    its tests from v15 (needs `tools/output.sh`).
30. Bundle v16: `tools/output.sh`, `tools/release.sh`, `tools/same-code.sh`,
    `tools/review.sh` and their tests from v16 (all need `tools/output.sh`;
    a project that copied `templates/output.sh` of v14/v15 keeps the same
    file under the same name).
31. Bundle v17, GitHub projects: CI from `templates/ci.yml` v17 - one step
    `gate: <name>` per gate, but the triggers of v17: gates on pull
    requests into `main`/`develop` only, job `release-check` alone on a
    tag, no run on branch pushes, `workflow_dispatch`, pip cache. A project
    with its own workflow keeps its file name and workflow name and takes
    over the steps; never add triggers (each extra trigger repeats a run
    whose tree a pull request already tested).
32. Bundle v19, GitHub projects: `tools/release.sh` and
    `tests/test_release_tools.py` from bundle v19 (gh 2.45 without
    `pr checks --json`, visible registration wait, job progress, tests
    with `NO_COLOR=1`); Forgejo projects: `tests/test_release_tools.py`
    from v19 (`NO_COLOR=1`).
33. Bundle v20, GitHub projects: `tools/release.sh` and
    `tests/test_release_tools.py` from bundle v20 (required checks only).
34. Bundle v21, every project: `tools/output.sh`, `tools/pytest_progress.py`,
    `tools/bundle_tests.py` (new), `tools/same-code.sh`, `tools/review.sh`,
    `tools/release.sh` (GitHub: from `tools/github/release.sh`) and
    `tests/test_release_tools.py` (GitHub: from
    `tests/test_release_tools_github.py`, now copied unchanged),
    `tests/test_review.py`, all byte for byte; `tools/bundle.sha256` from
    `manifests/<platform>.sha256`; `tests/conftest.py`:
    `pytest_plugins = ["pytest_progress", "bundle_tests"]`;
    `pytest-xdist` into the dev dependencies; `tools/check.sh`: the
    `workers` function, `--yes`, `XDIST` in the tests gate (from
    `templates/check.sh`, keep the project's own gate commands and the
    check cache); tests with a fixed wait made to wait for their text.
    Verify with `sha256sum -c tools/bundle.sha256`.
35. Bundle v21, GitHub projects, by hand on GitHub: the settings of
    chapter 11 ("GitHub settings for this"): no pull request requirement in
    the classic protection, required checks from GitHub Actions, ruleset
    "review by owner" with the owner as bypass. Without them `release.sh`
    still works through the fallback, with three CI runs as before.
36. Bundle v22, every project: `tools/answers.sh` (new), `tools/release.sh`,
    `tools/pytest_progress.py`, `tests/test_release_tools.py` byte for byte;
    `tools/bundle.sha256` from `manifests/<platform>.sha256`; `tools/check.sh`:
    the new `workers` function and the block that sources `tools/answers.sh`
    (from `templates/check.sh`). Optionally, per user once:
    `~/.config/dev-conventions/release.conf` from `examples/release.conf.sample`.
37. Bundle v23, every project: `tools/release.sh` and its tests byte for byte;
    `tools/bundle.sha256` from the manifest; in `tools/check.sh` the check
    cache per gate (`templates/check.sh`, or the three blocks of
    `templates/check-cache.sh` in place of the old ones); a project test that
    copies bundle files into a test repository (session-snap and mediatools:
    `tests/test_apply_release.py`) takes the `tools/` entries of
    `tools/bundle.sha256` instead of a fixed list; `<tool> update` passes
    `--resume` and `--abandon` on to `release.sh`.
38. Bundle v24, every project: output of loops over units like
    `templates/output-demo.sh --units` (chapter 2, rule 12); `<tool>
    update`: archives applied before and `mv --backup=numbered` (chapter
    12, `reference/mediatools-apply-release.sh`); CONTRIBUTING: one owner per
    feature branch, keep it current by rebase, `--force-with-lease` only on
    the own feature branch, `git pull --ff-only` on `main`/`develop`
    (chapter 3). GitHub projects, by hand: "Require linear history" off,
    merge commits only (squash and rebase merging off), "Require branches to
    be up to date before merging" on (chapter 11). No bundle file that a
    project copies byte for byte changed; `tools/bundle.sha256` stays.
40. Bundle v26, every project: a `## How this project is built` section in
    the README (CI badge, Mermaid diagram, recording of `tools/check.sh`
    from `docs/images/check.tape`, link to the public conventions;
    chapter 2, rule 13); the project's `tools/privacy_scan.py` lists
    `.tape` as text source of images. No byte-copied bundle file changed;
    `tools/bundle.sha256` stays.
41. Bundle v27, once per user: `~/.config/dev-conventions/privacy/sources.txt`
    from `examples/privacy/sources.sample.txt` (`chmod 600`) for the terms
    that a tool derives itself (folder names, a list outside
    `~/.config/<tool>/privacy/`); then `scripts/check.sh` in the bundle clone.
    Every project: a tool whose privacy lists are not in
    `~/.config/<tool>/privacy/denylist.txt` and `allowlist.txt` moves them
    there at its next release (item 5). No byte-copied bundle file changed;
    `tools/bundle.sha256` stays.
39. Bundle v25, every project with `<tool> update`: stale downloads and old
    apply scripts are moved to the releases folder after a run without
    error, never deleted; archives with only `blob=` lines are recognised
    as applied before; `LC_ALL=C mv -v --backup=numbered` (chapter 12,
    `reference/mediatools-apply-release.sh`). No byte-copied bundle file
    changed; `tools/bundle.sha256` stays.

42. Bundle v28, every project:
    * `install.sh` from `templates/install.sh` (fill in the project block;
      a private host goes into `~/.config/<tool>/install.conf`, never into
      the file); a former own installer is replaced; old-layout moves go
      into the program's first start (chapter 6); check the part after the
      project block with `sed '1,/^# --- end of project block/d' install.sh
      | sha256sum` against `manifests/install-body.sha256`;
    * `<tool> update` step 1 uses `~/.local/share/<tool>/install.sh
      --latest` and then that file, so users without a clone get updates;
    * `tools/release.sh` (both variants) and `tests/test_release_tools.py`
      byte for byte (no install question without `./install.sh`; GitHub:
      last progress line of a finished job); `tools/bundle.sha256` from the
      new manifest;
    * a project with `<tool> update`: `--resume` and `--abandon` as in
      `reference/mediatools-apply-release.sh`;
    * secrets in the keyring and third-party upstream tools (chapter 2,
      rules 14 and 15), if not done yet.
43. Bundle v29, every project:
    * the project's privacy scan also reads
      `~/.config/dev-conventions/privacy/denylist.txt`, `allowlist.txt`
      and `sources.txt` (union with its own lists; chapter 5); terms that
      concern every project move there from the project lists;
    * `tools/answers.sh`, `tools/release.sh` (both variants) and
      `tests/test_release_tools.py` byte for byte (answers `REVIEW` and
      `SIGN`, chapter 7); `tools/bundle.sha256` from the new manifest;
    * the wording rule (chapter 10): no bare ambiguous word in code,
      documentation and new commit messages;
    * once per user, if tags are to be signed: the git settings of
      chapter 7, the public key as "Signing Key" on GitHub, the same key
      in `ALLOWED_SIGNERS` of the project's `install.sh`.
44. Bundle v31, every fork of someone else's project (chapter 14):
    * `check.sh`, `privacy_scan.py` (from `fork_privacy_scan.py`) and the
      new `own_gates.py` of the gates branch from `templates/fork/`; carry
      over the project block and set `UPSTREAM_CHECKS` (`yes` when
      upstream has checks of its own, else `no` with `TESTS` and
      `TOOLCHAIN`);
    * `.venv/` in the `.gitignore` of the gates branch.
45. Bundle v32, design and architecture (chapter 15):
    * the rules apply to every new module and to every change from now
      on; existing code is not rebuilt for them;
    * the first load-bearing decision taken after v32 starts
      `docs/decisions/` with record `0001`;
    * no limit of pylint's design checker is raised in `pyproject.toml`;
      an exception without a reason gets one when its file is next
      changed;
    * no file that projects copy byte for byte changed -
      `tools/bundle.sha256` stays.

46. Bundle v33, documentation in step with the code (chapter 16):
    * copy `templates/docs_state.py`, `docs_names.py`, `docs_links.py`,
      `docs_change.py` and `build_docs.sh` to `tools/`,
      `templates/test_docs_current.py` to `tests/`, `manifests/docs.sha256`
      to `tools/docs.sha256` (byte for byte) and `templates/docs_project.py`
      to `tools/`; fill in the last one;
    * give every generator a function that returns its output without
      writing, independent of Python version and release;
    * move PDF options from command lines into the front matter, remove
      release number and date from the titles of living documents;
    * run `tools/build_docs.sh --all` once and commit; close every finding of
      `tools/docs_state.py` in the documentation, do not exempt it;
    * CONTRIBUTING names `tools/build_docs.sh` and the two comments of
      `CHANGELOG.md` (`docs/CONTRIBUTING-release-section.md`);
    * mediatools: these files replace its own `tools/docs_state.py`,
      `tools/build_docs.sh` and `tests/test_docs_current.py` of 1.32.3;
    * tests isolate `HOME` and the `XDG_*` folders (chapter 5);
    * no file listed in `tools/bundle.sha256` changed, it stays.

47. Bundle v34, gates that read a tool's report (chapters 5 and 14):
    * forks: `check.sh` and `own_gates.py` of the gates branch from
      `templates/fork/`, project block carried over;
    * a project whose own gate reads the output of a tool follows the rule
      of chapter 5 at its next release;
    * own CA certificates in `/usr/local/share/ca-certificates/` are
      readable for everyone (chapter 14);
    * no file listed in `tools/bundle.sha256` changed, it stays.

48. Bundle v35, only a tool that starts at login (chapter 2, rule 16):
    * its entry from `templates/autostart.desktop` as
      `src/<package>/data/autostart.desktop`; `<tool> autostart` prints the
      `sudo install` command;
    * install the entry once, move the old one out of `~/.config/autostart`,
      check the list of units after the next login;
    * `/etc/xdg/autostart/<tool>.desktop` in the table "local files of a
      developer" and in the backup list;
    * no file listed in `tools/bundle.sha256` changed, it stays.

# Appendix D and E - moved to their project

Up to v25 these appendices held notes of one tool (the commands of one push
and a tool-specific exclusion rule). Since v26 they live in that tool's own
repository: the bundle is public and describes only what applies to every
project (chapter 2, rule 13).

# Appendix F - Template files (bundle)

| File in the bundle | Copy to | Purpose |
|---|---|---|
| `templates/check-venv.sh` | start of `tools/check.sh`, after `cd` to the project root | activation of the development venv for the check only (chapter 5) |
| `templates/check-cache.sh` | three blocks into a project's own `tools/check.sh` (places named in the file) | since v23 every gate once per tree (chapter 5); the same code is part of `templates/check.sh` |
| `tools/github/release.sh` | `tools/release.sh` (GitHub projects) | release script with pull requests and required checks (chapter 11) |
| `templates/install.sh` | `install.sh` (every project; edit only the project block) | stand-alone installer (chapter 6); since v28 |
| `manifests/install-body.sha256` | - (compare) | SHA-256 of the part of `templates/install.sh` after the project block; written by `manifests/make.sh` |
| `tests/test_install_template.py` | - | its 15 tests: sources in order, `install.conf`, signed tags, package index, system packages, foreign link, copy and state |
| `tests/test_reference_apply_release.py` | - | its 4 tests of `--resume`, `--abandon` and the refusal after a stopped release |
| `tests/test_versions.py` | - | keeps skill, handover and README of the repository at the same version (chapter 10) |
| `tests/test_handover_pdf.py` | - | since v29: the handover PDF names the SHA-256 of the handover Markdown next to it (chapter 10) |
| `tests/test_wording.py` | - | since v29: no bare ambiguous word in any file of the bundle (chapter 10) |
| `docs/build-pdf.sh` | - | builds `docs/dev-conventions-handover.pdf` from `docs/dev-conventions-handover.md` and writes the SHA-256 of the Markdown into the PDF (since v29) |
| `tests/test_release_tools_github.py` | `tests/test_release_tools.py` (GitHub projects) | its 51 tests with a fake `gh` (behaves like gh 2.45) and a bare origin that can refuse direct pushes like a protection rule; since v21 copied unchanged (it finds `tools/release.sh` itself) |
| `templates/bundle_tests.py` | `tools/bundle_tests.py`, loaded from `tests/conftest.py` | skips the tests of unchanged bundle files (chapter 5) |
| `tools/answers.sh` | `tools/answers.sh` (sourced by both `release.sh` variants and `check.sh`) | answers given in advance (chapter 11) |
| `examples/release.conf.sample` | `~/.config/dev-conventions/release.conf` or `~/.config/<tool>/release.conf` | every key with its default |
| `tests/test_answers.py` | - | its 3 tests: defaults, files, XDG rule, wrong lines, sample (since v29 with `REVIEW` and `SIGN`) |
| `manifests/github.sha256`, `manifests/forgejo.sha256` | `tools/bundle.sha256` | the files copied byte for byte, with their SHA-256; `manifests/make.sh` writes them, `tests/test_manifests.py` checks them |
| `templates/check.sh` | `tools/check.sh` | quality gates in the binding look: stages, PASS/FAIL/SKIP, `--fast`, `--only <gate>`, result block; adapt the gate commands, add the check cache |
| `tests/test_check_template.py` | - | its 21 tests with fake gate tools (since v23 the check cache per gate) (since v21 the number of test workers, since v22 `TEST_WORKERS` from the answer files and the waiting time of its question), that `templates/ci.yml` has one step per gate and gates each tree once |
| `templates/pytest_progress.py` | `tools/pytest_progress.py`, loaded from `tests/conftest.py` | progress bar instead of pytest's dots (running module, also under pytest-xdist), the five slowest tests and three slowest modules |
| `tests/test_pytest_progress.py` | - | its 5 tests: lines in a pipe, switched off, running module, pytest-xdist, pytest-xdist quiet |
| `templates/ci.yml` | `.github/workflows/ci.yml` (GitHub projects) | job `gates (<python>)` per Python version on pull requests, one step `gate: <name>` per gate; job `release-check` on tags; set `PACKAGE` |
| `tools/output.sh` | `tools/output.sh` | shared output library sourced by the scripts (chapter 2, rule 12); until v15 `templates/output.sh` |
| `examples/privacy/sources.sample.txt` | `~/.config/dev-conventions/privacy/sources.txt` (`chmod 600`) | private term sources of the bundle's privacy gate: `folders PATH [except NAME,NAME]`, `list PATH` (chapter 5); invented paths |
| `templates/showcase.tape` | `docs/images/check.tape` | VHS recording script of `tools/check.sh` for the README (chapter 2, rule 13); `vhs docs/images/check.tape` writes `docs/images/check.gif` |
| `templates/output-demo.sh` | - (reference; run it) | binding format template of the console output (chapter 2, rule 12); since v24 `--units` shows a loop over several units |
| `tests/test_output_demo.py` | - | its 7 tests: plain text in a pipe, colour rules, failing gate, units, title width, English dialogs, library leaves the caller alone |
| `tools/review.sh` | `tools/review.sh` (every project) | four-eyes review: two refs as real copies in Beyond Compare, sides named (chapter 8) |
| `tests/test_review.py` | `tests/` | its 4 tests with a fake `bcompare` |
| `reference/mediatools-apply-release.sh` | - (reference) | update command of mediatools 1.14.0: newer release, then patch archives (chapter 12); since v24 with archives applied before and `mv --backup=numbered` from filetag; since v25 nothing deleted, applied before also by blob hashes; since v28 `--resume`/`--abandon` after a stopped release |
| `templates/fork/check.sh` | `check.sh` of the orphan branch `tooling/gates` of a fork (edit only the project block) | private gates of a fork (chapter 14, v30); since v31 `UPSTREAM_CHECKS=no` for a project without checks of its own; since v34 `json_report` |
| `templates/fork/fork_privacy_scan.py` | `privacy_scan.py` of the gates branch | privacy scan of our own changes with the shared and the project's lists (v30); since v31 also the wording rule |
| `templates/fork/own_gates.py` | `own_gates.py` of the gates branch | since v31: pycodestyle, pylint, mypy, bandit, shellcheck on our own lines only; since v34 a checker that stopped fails the gate |
| `templates/fork/pre-push.sh` | `hooks/pre-push` of the gates branch | runs `check.sh` before every push |
| `tests/test_fork_gates.py` | - | its 27 tests: own lines only, lists, identities, orphan branch, wording rule, own gates, `check.sh` without upstream checks, reports with log lines around them, unreadable reports |
| `templates/docs_project.py` | `tools/docs_project.py` (edit it) | since v33: what the documentation checks must know about the project (chapter 16) |
| `templates/docs_state.py`, `templates/docs_names.py`, `templates/docs_links.py`, `templates/docs_change.py` | `tools/` | since v33: the documentation checks (chapter 16) |
| `templates/build_docs.sh` | `tools/build_docs.sh` | since v33: generated files, images and PDFs up to date with one command, `--check`, `--all` |
| `templates/test_docs_current.py` | `tests/test_docs_current.py` | since v33: one test per check, in the gate `tests` |
| `manifests/docs.sha256` | `tools/docs.sha256` | since v33: SHA-256 of the files of chapter 16 that are copied byte for byte |
| `tests/test_docs_templates.py` | - | its 28 tests on an invented project with fake pandoc and mmdc; also the links of the bundle |
| `templates/autostart.desktop` | `src/<package>/data/autostart.desktop` (replace the placeholders) | since v35: autostart entry for a tool that starts at login, also with an encrypted home folder (chapter 2, rule 16) |
| `tests/test_autostart_template.py` | - | its 5 tests with the real generator of systemd: home locked and unlocked, a direct path into the locked home |
| `templates/selfrestart.py` | `src/<package>/core/selfrestart.py` | class `SelfRestart`: builds the switch command line, probes the installed release, replaces the process (chapter 13); set `PACKAGE` |
| `tests/test_selfrestart_template.py` | `tests/` | its tests (fake installed release, command line, rejection, failing `execv`) |

The request and answer files (`RunControl` in mediatools) and the check at
the safe point depend on the tool's job structure and stay project code.

# Sources

Link check 2026-11-28: all 40 addresses of this handover were opened; 38 answered with the expected page, the two exceptions are marked at their entry.

Link status: the environment that wrote this handover cannot fetch most of
these hosts directly. **[fetched 2026-11-21]**: page retrieved directly;
**[found 2026-11-21]** / **[found 2026-11-20]**: the URL was returned by a
web search on that date.

1. XDG Base Directory Specification:
   <https://specifications.freedesktop.org/basedir/latest/> [found 2026-11-20]
2. ArchWiki, XDG Base Directory:
   <https://wiki.archlinux.org/title/XDG_Base_Directory> [found 2026-11-20; on 2026-11-28 the checker got only a bot-protection page, not checked]
3. Launchpad bug 1968007, `~/.local/bin` in PATH:
   <https://bugs.launchpad.net/ubuntu/+source/bash/+bug/1968007> [found 2026-11-20]
4. Semantic Versioning 2.0.0: <https://semver.org/> [found 2026-11-20]
5. git-format-patch: <https://git-scm.com/docs/git-format-patch> [found 2026-11-20]
6. git-am: <https://git-scm.com/docs/git-am> [found 2026-11-20]
7. git-archive (export-ignore, export-subst):
   <https://man.archlinux.org/man/git-archive.1> [found 2026-11-20]
8. githooks (pre-push, core.hooksPath):
   <https://git-scm.com/docs/githooks.html> [found 2026-11-20]
9. pip, local project installs (editable):
   <https://pip.pypa.io/en/stable/topics/local-project-installs.html> [found 2026-11-20]
10. PyPA, dependency specifiers (extras):
    <https://packaging.python.org/specifications/dependency-specifiers/> [found 2026-11-20]
11. GNU Bash manual, filename expansion:
    <https://www.gnu.org/s/bash/manual/html_node/Filename-Expansion.html> [found 2026-11-20]
12. SQLite UPSERT: <https://sqlite.org/lang_upsert.html> [found 2026-11-20]
13. V. Driessen, A successful Git branching model (git-flow):
    <https://nvie.com/posts/a-successful-git-branching-model/> [found 2026-11-21]
14. git-rebase: <https://kernel.org/pub/software/scm/git/docs/git-rebase.html> [found 2026-11-21]
15. git merge options (`--no-ff`, `--ff-only`):
    <https://git-scm.com/docs/merge-options> [found 2026-11-21]
16. git-difftool (`--dir-diff`, tool `bc`, `--symlinks`/`--no-symlinks`):
    <https://man.archlinux.org/man/git-difftool.1.en> [found 2026-11-21];
    <https://git-scm.com/docs/git-difftool> [fetched 2026-11-25]: in
    `--dir-diff` mode the default creates symlinks to the working tree
    when the right-hand side equals it; `--no-symlinks` creates copies;
    no option names the sides
17. Scooter Software, Using Beyond Compare with Version Control Systems:
    <https://www.scootersoftware.com/kb/vcs> [fetched 2026-11-21; on 2026-11-28 it showed the home page of Scooter Software - possibly moved];
    command line reference (`/lefttitle`, `/righttitle`, Linux prefix
    `-`, return codes, 100 and above are errors):
    <https://www.scootersoftware.com/v4help/command_line_reference.html>
    [fetched 2026-11-25]
18. ShellCheck: <https://www.shellcheck.net/> [not checked]; Ubuntu package
    `shellcheck` (installed and run in the environment that wrote this
    handover, version 0.9.0, 2026-11-21)
19. Python documentation, `os` process management, `exec*` functions
    (replace the current process, same process ID on Unix, buffers not
    flushed): <https://docs.python.org/3/library/os.html#process-management>
    [not fetched]; wording checked in the CPython documentation commit
    <https://git.joshthomas.dev/mirrors/cpython/commit/ac77166e907e5775691f45ca5e9e070cf53378ce.diff>
    [found 2026-11-21] and issue
    <https://github.com/python/cpython/issues/133102> [found 2026-11-21]
20. GitHub CLI manual, `gh pr checks` (`--watch`, `--required`,
    `--json`, `--interval`, exit code 8 for pending checks):
    <https://cli.github.com/manual/gh_pr_checks> [found 2026-11-21];
    options and JSON fields checked against `gh pr checks --help` of
    gh 2.89.0 on 2026-11-24
21. GitHub CLI manual, `gh pr merge` (`--merge`, `--subject`,
    `--delete-branch`): <https://cli.github.com/manual/gh_pr_merge>
    [found 2026-11-21]
22. IPython documentation, autoreload, caveats ("Reloading Python modules
    in a reliable way is in general difficult"):
    <https://ipython.readthedocs.io/en/6.x/config/extensions/autoreload.html>
    [found 2026-11-21]
23. GitHub Docs, About protected branches:
    <https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches>
    [found 2026-11-21]
24. GitHub Docs, Troubleshooting required status checks (checks must pass
    on the latest commit; up-to-date branches):
    <https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks>
    [found 2026-11-21]
25. tmpfiles.d(5), line type `D` (create a directory, remove its contents
    at boot; age field for periodic cleanup):
    <https://www.freedesktop.org/software/systemd/man/254/tmpfiles.d.html>
    [found 2026-11-21]; Ubuntu 24.04 `/usr/lib/tmpfiles.d/tmp.conf`
    (`D /tmp 1777 root root 30d`) [read 2026-11-21 on an Ubuntu 24.04
    system]
26. pycodestyle documentation, Introduction (default line length 79;
    project options only from `setup.cfg` or `tox.ini`):
    <https://pycodestyle.pycqa.org/en/latest/intro.html> [fetched 2026-11-25]
27. GitHub CLI manual, `gh run view` (`--log-failed`):
    <https://cli.github.com/manual/gh_run_view> [fetched 2026-11-25]; option checked against
    `gh run view --help` of gh 2.89.0 on 2026-11-25
28. pytest documentation, hook reference (`pytest_report_teststatus`,
    `pytest_runtest_logreport`, `pytest_terminal_summary`, hook wrappers):
    <https://docs.pytest.org/en/stable/reference/reference.html#hooks>
    [fetched 2026-11-25, hook section not read - too long]; the hooks are
    proven by the plugin tests with pytest 9.1.1 on 2026-11-25
29. GitHub Docs, About protected branches ("After all required status
    checks pass, any commits must either be pushed to another branch and
    then merged or pushed directly to the protected branch"):
    <https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches>
    [fetched 2026-11-27]
30. GitHub Docs, Troubleshooting required status checks (pull requests that
    are up to date and pass their required checks can be merged locally
    and pushed): <https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks>
    [search result 2026-11-27]
31. GitHub Docs, Pull request merges (indirect merges are marked as
    merged): <https://docs.github.com/en/pull-requests/reference/pull-request-merges>
    [search result 2026-11-27]
32. GitHub Docs, Status checks (anyone with write permission can set the
    state of any status check): <https://docs.github.com/en/enterprise-server@3.21/pull-requests/reference/status-checks>
    [search result 2026-11-27, Enterprise Server 3.21 edition]
33. GitHub Changelog 2021-12-01, Ensure required status checks provided by
    the intended app: <https://github.blog/changelog/2021-12-01-ensure-required-status-checks-provided-by-the-intended-app/>
    [search result 2026-11-27]
34. GitHub Docs, About rulesets (bypass list; rules of all rulesets are
    aggregated, the most restrictive applies):
    <https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets>
    [search result 2026-11-27]
35. GitHub Docs, Supported runners and hardware resources (ubuntu-latest:
    4 CPU on public, 2 CPU on private repositories):
    <https://docs.github.com/en/actions/reference/runners/github-hosted-runners>
    [search result 2026-11-27]
36. Launchpad, libnotify-bin in Ubuntu noble ("sends desktop notifications
    to a notification daemon", provides `notify-send`):
    <https://launchpad.net/ubuntu/noble/amd64/libnotify-bin> [search result
    2026-11-27]; the file list was not reachable - check on the machine:
    `command -v notify-send`
37. coreutils: `--update=none` since 9.3, `-n` fails when it skips since
    9.2 (Pádraig Brady on bug-coreutils, 2023-12-15):
    <https://go.mail-archive.com/bug-coreutils@gnu.org/msg33352.html>; the
    warning of coreutils 9.4 on Ubuntu 24.04:
    <https://lists.gnu.org/archive/html/coreutils/2025-06/msg00001.html>
    [fetched 2026-11-28]
38. S. Davies, Protect our Git Repos, Stop Foxtrots Now! (Atlassian blog;
    foxtrot merges change the first-parent history of origin/master):
    <https://www.atlassian.com/blog/it-teams/stop-foxtrots-now>
    [search result 2026-11-30]
39. GNU findutils manual, `-size` ("the size is rounded up to the next
    unit"; `-size -1M` matches only empty files):
    <https://www.gnu.org/software/findutils/manual/html_mono/find.html>
    [fetched 2026-11-30]; checked with `bfs` 4.1.1, which follows GNU find
    here, in Claude's sandbox: `-size +1M -size -1G` found nothing,
    `-size +1048576c -size -1073741824c` the 2 MiB file
40. GitHub Docs, Keeping your pull request in sync with the base branch
    ("Update with merge commit" / "Update with rebase"):
    <https://docs.github.com/en/pull-requests/how-tos/create-pull-requests/keeping-your-pull-request-in-sync-with-the-base-branch>
    [search result 2026-11-30]
41. git-push, `--force-with-lease`:
    <https://git-scm.com/docs/git-push> [search result 2026-11-30]
42. GitHub Docs, Approving a pull request with required reviews ("Pull
    request authors cannot approve their own pull requests"):
    <https://docs.github.com/en/pull-requests/how-tos/review-pull-requests/approving-a-pull-request-with-required-reviews>
    [search result 2026-11-30]
43. GitHub Docs, About protected branches ("Require linear history":
    pull requests into the branch must use a squash or a rebase merge):
    <https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches>
    [search result 2026-11-30]
44. GitHub Docs, Configuring commit merging for pull requests:
    <https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/configuring-commit-merging-for-pull-requests>
    [search result 2026-11-30]
45. GitHub Docs, Configuring commit squashing / commit rebasing for pull
    requests:
    <https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/configuring-commit-squashing-for-pull-requests>,
    <https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/configuring-commit-rebasing-for-pull-requests>
    [search result 2026-11-30]

46. GitHub Docs, Creating diagrams (Mermaid in Markdown files, rendered by
    GitHub):
    <https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams>
    [search result 2026-11-30]
47. VHS, terminal recordings from `.tape` scripts (Charm):
    <https://github.com/charmbracelet/vhs>; manual page vhs(1):
    <https://man.archlinux.org/man/vhs.1.en> [search result 2026-11-30]

48. pytest-xdist documentation, Distributing tests across multiple CPUs
    (`--dist load`: pending tests to any available worker; `--dist
    loadscope`: grouped by module for test functions and by class for test
    methods): <https://pytest-xdist.readthedocs.io/en/stable/distribution.html>
    [fetched 2026-11-30]
49. GitHub Docs, Adding a new SSH key to your GitHub account (the same key
    for authentication and signing is uploaded twice, key type "Signing
    Key"):
    <https://docs.github.com/en/authentication/connecting-to-github-with-ssh/adding-a-new-ssh-key-to-your-github-account>
    [fetched 2026-12-12]
50. GitHub Docs, Telling Git about your signing key (SSH: `gpg.format ssh`,
    `user.signingkey`, an existing key may be used, git 2.34 or newer):
    <https://docs.github.com/en/authentication/managing-commit-signature-verification/telling-git-about-your-signing-key>
    [fetched 2026-12-12]
51. D. L. Parnas, On the Criteria To Be Used in Decomposing Systems into
    Modules, Communications of the ACM 15 (12), December 1972, pages
    1053-1058, DOI 10.1145/361598.361623 (information hiding: a module
    hides a design decision that is likely to change); record of the
    article: <https://experts.mcmaster.ca/scholarly-works/2169027>
    [search result 2026-12-20]
52. Martin Fowler, Published Interface (an interface used outside the
    code base that defines it; public is not published):
    <https://martinfowler.com/bliki/PublishedInterface.html>
    [search result 2026-12-20]
53. Pylint documentation, all options (design checker: `max-args`,
    `max-attributes`, `max-branches`, `max-locals`, `max-returns`,
    `max-statements`); the defaults of chapter 15 were read from pylint
    4.2.0 with `pylint --generate-toml-config`:
    <https://pylint.readthedocs.io/en/latest/user_guide/configuration/all-options.html>
    [search result 2026-12-20]
54. Michael Nygard, Documenting Architecture Decisions, 2011 (short
    records with context, decision and consequences, kept in the
    repository):
    <https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions>
    [search result 2026-12-20]
55. Microsoft Learn, dotnet package list (`--vulnerable`; `--format json`
    since .NET SDK 7.0.200):
    <https://learn.microsoft.com/dotnet/core/tools/dotnet-list-package>
    [fetched 2026-12-28]
56. systemd v255, source of `systemd-xdg-autostart-generator`
    (`xdg_autostart_format_exec_start` and `TryExec`: no unit when the
    program is not found; a folder that is missing is reported only at debug
    level):
    <https://github.com/systemd/systemd/blob/v255/src/xdg-autostart-generator/xdg-autostart-service.c>,
    <https://github.com/systemd/systemd/blob/v255/src/xdg-autostart-generator/xdg-autostart-generator.c>
    [fetched 2026-12-30]
57. fscrypt README, Enabling the PAM module (the session line of
    `pam_fscrypt.so` before `pam_systemd.so`):
    <https://github.com/google/fscrypt/blob/master/README.md#enabling-the-pam-module>
    [fetched 2026-12-30]; `/usr/share/pam-configs/fscrypt` (package
    libpam-fscrypt) and `/usr/share/pam-configs/systemd` (package
    libpam-systemd) of Ubuntu [read 2026-12-30]
58. systemd v255, loginctl(1), `enable-linger` (a user manager is started
    at boot and kept after logouts):
    <https://github.com/systemd/systemd/blob/v255/man/loginctl.xml>
    [fetched 2026-12-30]

# Glossary

**Architecture decision record** - short text file that states one
load-bearing decision with its context, its consequences and the
alternatives not chosen; never rewritten, replaced by a later record
(chapter 15). See source 54.

**Autostart entry** - a `.desktop` file in `/etc/xdg/autostart` or
`~/.config/autostart`; the desktop starts its program at login, under
systemd as the user unit `app-<name>@autostart.service` (chapter 2, rule
16). See source 56.

**Contract (of a module)** - what a module promises to its callers: its
public names, their arguments, results and errors; the tests of the
contract use only these (chapter 15).

**Design checker** - the part of pylint that counts branches, statements,
arguments, local variables, return statements and attributes and reports
a function or class above its limit (chapter 15). See source 53.

**fscrypt** - encryption of single folders by the Linux file system; the
module `pam_fscrypt.so` unlocks the home folder at login (chapter 2, rule
16). See source 57.

**Import cycle** - module A imports module B and B, directly or through
other modules, imports A; forbidden (chapter 15).

**Information hiding** - a module keeps one design decision to itself, so
that changing the decision changes only that module (chapter 15). See
source 51.

**Lingering** - setting of systemd-logind by which the user manager of a
user starts at boot instead of at login (chapter 2, rule 16). See source 58.

**Living document** - a document that follows every release, in contrast to
a dated one that describes one past state (chapter 16).

**Published interface** - an interface that users, scripts or other tools
rely on outside the code that defines it; frozen except for compatible
extensions (chapter 15). See source 52.

**Allowed signers** - list of public SSH keys with a name each, given to
`git verify-tag` as `gpg.ssh.allowedSignersFile`; a tag is accepted only
with a signature of one of them (chapter 6).

**Dependency confusion** - attack in which pip takes a package of the same
name from the public index instead of the own one; avoided with
`--index-url` instead of `--extra-index-url` (chapter 6).

**`install.conf`** - per-user file `~/.config/<tool>/install.conf` with the
sources of the installer; read, never run (chapter 6).

**Signed tag** - an annotated git tag that carries a signature made with a
private key (`git tag -s`; with `gpg.format ssh` an SSH key); anyone with
the public key can check it (`git verify-tag`). Since v29 `release.sh`
signs release tags (answer `SIGN`).

**Review gate** - `REVIEW=gate` of `release.sh` (since v29): Beyond
Compare opens before the merge and the run continues only after a person
answers "Reviewed and OK?" with yes.

**Keyring (Secret Service)** - the desktop's encrypted store for secrets
(GNOME Keyring, KWallet), used through the Python package `keyring`
(chapter 2, rule 14).

**Pull mirror** - repository on the own Forgejo that fetches another
repository at a fixed interval; read-only until it is converted (chapter 2,
rule 15).

**Trust on first use** - the first contact is trusted (here: the key that
the first downloaded `install.sh` brings); every later check builds on it.

**Term source** - a line of `~/.config/dev-conventions/privacy/sources.txt`
that gives the bundle's privacy gate terms from outside the list files:
the names of the folders below a place (`folders`) or one more term file
(`list`); chapter 5.

**`--dist load` / `--dist loadscope`** - distribution modes of
pytest-xdist: each test to the next free worker, or whole modules (test
functions) and classes (test methods) to one worker. See source 48.

**Mermaid** - text syntax for diagrams (flow charts, sequence diagrams,
git graphs) that GitHub draws in Markdown files. See source 46.

**Showcase** - the README section `## How this project is built`
(chapter 2, rule 13).

**VHS** - tool that records a terminal session from a `.tape` script as
GIF or video. See source 47.

**First parent** - the first of the two parents of a merge commit: the
commit that was checked out when `git merge` ran. Following only first
parents from a branch tip (`git log --first-parent`) gives the main line
of that branch. See source 38.

**Foxtrot merge** - a merge commit whose second parent is the previous tip
of `origin/<branch>`; pushed, it moves the branch so that its first-parent
line runs through a local commit. Forbidden (chapter 3). See source 38.

**`--force-with-lease`** - forced push that overwrites the branch on the
server only if it still has the state the local clone last saw. See
source 41.

**Numbered backup** - `mv --backup=numbered`: an existing target is kept
as `<name>.~1~`, `<name>.~2~`, ... instead of being overwritten.

**Annotated tag** - git tag stored as its own object with author, date and
message (`git tag -a`); here the message is the release message. See
source 5.

**Bit-identical** - two references whose tree hashes are equal.

**Answers given in advance** - the answer of a question of `release.sh` or
`check.sh`, set before the run in `release.conf` or by an option, so the
question is printed instead of asked.

**Check cache** - `.git/checked-gates`: the gates that passed for a tree,
Python version and set of packages; `check.sh` skips them (chapter 5).

**Bundle manifest** - `tools/bundle.sha256`: the files a project copied
byte for byte from the bundle, with their SHA-256 (format of `sha256sum`).

**Net time (tool time)** - the duration of a run without the time a
question waited for the person; "Total (tool)" in the time measurement.

**pytest-xdist** - pytest plugin that distributes the tests over several
processes (`-n <workers>`); `--dist loadscope` keeps a class or module on
one worker.

**Test worker** - one pytest-xdist process that runs a share of the tests;
`TEST_WORKERS` sets how many.

**Resume** - `release.sh --resume`: continue a stopped release at its
step, with the same commit (`.git/release-state`, chapter 11).

**Ruleset** - GitHub's newer form of branch rules; several apply at once,
and a bypass list can exempt roles such as the repository administrator.

**Blob hash** - git's hash of one file's content; `git rev-parse <ref>:<path>`.

**Difftool** - `git difftool`, starts an external comparison program on a
git diff; `--dir-diff` compares two whole folders. See source 16.

**Branch protection** - server rule on GitHub that forbids direct pushes
to a branch and allows merges only with green required checks. See
source 23.

**`exec` / `os.execv`** - replaces the program of the running process by
another one; the process ID stays. See source 19.

**Editable install** - `pip install -e`: the project directory is put on
the import path instead of copying files. See source 9.

**Extra** - named group of optional dependencies, requested as
`name[extra]`. See source 10.

**Fast-forward** - moving a branch pointer forward without a merge commit
(`git merge --ff-only`). See source 15.

**Feature branch** - short-lived branch from `develop` for one change. See
source 13.

**Filename expansion (globbing)** - the shell replaces words with `*`, `?`
or `[` by matching file names. See source 11.

**`git am`** - applies mailbox patches as commits. See source 6.

**`git archive`** - writes the files of a commit or tree into a tar/zip
archive. See source 7.

**`git format-patch`** - writes commits as mailbox patches. See source 5.

**git-flow** - branching model with `main`, `develop`, feature, release and
hotfix branches. See source 13.

**Guard** - a command in a chain whose only purpose is to stop the chain
with a non-zero exit code when a precondition is not met.

**Hook (pre-push)** - script git runs before a push; non-zero exit aborts
it. See source 8.

**Hotfix branch** - branch from `main` for an urgent fix of the released
version, merged into `main` and `develop`. See source 13.

**No-fast-forward merge** - `git merge --no-ff`: always writes a merge
commit, so the merged branch stays visible as one unit. See source 15.

**Quality gate** - automated check that must pass before code is accepted.

**Patch archive** - `<tool>-<kind>-<name>.tar.gz` with the patches and
`patch.info` (branch, base and result hashes, part, message); chapter 10.

**PID** - process ID, the number the kernel gives a running process.

**Pull request (PR)** - request on the server to merge one branch into
another; with branch protection the merge needs green required checks.

**Rebase** - re-applying the commits of a branch onto another base.
See source 14.

**Required check** - CI job that must be green before a pull request may
be merged. See sources 20 and 24.

**Safe point** - moment between two work units at which no unit is half
done; the only moment a live update switches (chapter 13).

**shellcheck** - static analyser for shell scripts; the gate `shell`.
See source 18.

**Self-restart (live update)** - a running job replaces itself at a safe
point by the newly installed release with `os.execv`; chapter 13.

**Semantic Versioning** - MAJOR.MINOR.PATCH numbering by kind of change.
See source 4.

**Tree hash** - git's hash of a directory snapshot (all names and file
contents); `git rev-parse <ref>^{tree}`.

**UPSERT** - SQL insert that turns into an update for an existing row. See
source 12.

**`mktemp -d`** - creates a new, empty folder with a unique name under
`$TMPDIR` (default `/tmp`) and prints its path.

**systemd-tmpfiles** - service that creates and cleans volatile folders
such as `/tmp` according to `tmpfiles.d` rules. See source 25.

**venv** - self-contained Python environment with its own `bin/` and
`site-packages`.

**XDG Base Directory Specification** - freedesktop.org standard for the
locations of configuration, data, state and cache. See source 1.
