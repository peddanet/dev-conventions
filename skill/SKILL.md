---
name: dev-conventions
description: peddanet's engineering conventions for his own CLI tools: XDG layout, git-flow, release.sh, quality gates, patch archives, Forgejo vs GitHub. Use for any git/release/patch work.
---

# dev-conventions (handover v35, 2026-12-30)

Project standard for all own command-line tools of peddanet. Source of truth: `docs/dev-conventions-handover.md` (and `docs/dev-conventions-handover.pdf` built from it, both without version in their names since v29) in the public repository `peddanet/dev-conventions`, tag `v35`. It replaces handovers v1-v34 and `directory-layout-rules_v2_2026-11-20`, and the older rule "own tools and their data live under ~/scripts and ~/Projects".

Apply this skill whenever the user works on one of his own tool repositories (mediatools, session-snap, filetag, ...): branching, commits, releases, patches, install, update, check gates, directory paths. Rules are binding; deviations only on explicit request.

## 0. First step in every chat

1. Determine the platform of the repository: **Forgejo** (self-hosted) or **GitHub with branch protection** (e.g. mediatools). If unknown, ask. The platform decides which `release.sh` variant and which integration steps apply (section 7).
2. Never build on an assumed base. Ask for the tree hash:

~~~bash
git -C ~/Projects/<tool> rev-parse 'develop^{tree}'
~~~

3. If it differs from your base, ask for the source archive (whole project or only touched files):

~~~bash
git -C ~/Projects/<tool> archive --format=tar.gz -o ~/Downloads/<tool>-src.tar.gz develop
~~~

~~~bash
git -C ~/Projects/<tool> archive --format=tar.gz -o ~/Downloads/<tool>-files.tar.gz develop <path> <path>
~~~

4. The scripts (`tools/release.sh`, `tools/github/release.sh`, `tools/same-code.sh`, `tools/review.sh`, `tools/output.sh`, templates incl. `templates/install.sh`, `templates/output-demo.sh`, `templates/check.sh`, `templates/pytest_progress.py`, `templates/bundle_tests.py`, `templates/ci.yml`, `manifests/`, `tools/answers.sh`, `examples/release.conf.sample`, tests, `reference/mediatools-apply-release.sh`) are NOT embedded in this skill. Get them from these sources, in this order:
   1. **Local clone** (Claude Code on the user's machine): `~/Projects/dev-conventions`. Update it first, as normal user (reads/writes only that clone): `git -C ~/Projects/dev-conventions pull --ff-only && git -C ~/Projects/dev-conventions describe --tags`. Use the files from there.
   2. **GitHub, public repository `peddanet/dev-conventions`** (https://github.com/peddanet/dev-conventions, public since v26; the history up to v25 stays private in `peddanet/dev-conventions-history`): tag = bundle version. Without the GitHub integration, read single files with WebFetch from `https://raw.githubusercontent.com/peddanet/dev-conventions/<tag>/<path>`. In claude.ai chats attach the repository (GitHub integration) and read the files of the newest tag. Works only if GitHub is connected in Customize > Connectors and the Claude GitHub App has access to this repository; if access is refused, say so in one line and use source 3.
   3. **Artifact fallback** "dev-conventions bundle vN (<date>)", slug `18895617-17b2-44d0-bf80-506b19c49d49` (https://claude.ai/artifact/42jUb329BtF4wyM1mf8BgL): all text files of the newest bundle tag; its title names the version. Read with the artifact tools (`list_files` for paths and SHA-256, `read_file` for content). Scripts are stored as `<path>.txt` (host serves no `.sh`/`.py`); content is byte-identical - when delivering, write them back under the original name without `.txt`.

   4. **Tarball from the user**: `dev-conventions-bundle_vN_<date>.tar.gz` (see 5).

   **Skill drift check (v28):** compare this skill with `skill/SKILL.md` of the newest tag (local clone, or WebFetch of `https://raw.githubusercontent.com/peddanet/dev-conventions/<tag>/skill/SKILL.md`). If they differ, report the differing lines to the user before any other work; never build silently on either text. Rules that stand only in this skill are carried into the next bundle version (handover chapter 10).

   If the sources disagree, the newest tag in the repository wins; tell the user when the artifact is outdated. If no source is reachable, ask for the files. Never rewrite the scripts from memory. Never take the scripts from mediatools or any other tool repository. `skill/SKILL.md` in the repository is the versioned copy of this skill.

5. **Where the bundle is kept** - always name these exactly, and when the user needs to hand the bundle over, give him this command (normal user; writes one file to `~/Downloads`; `--prefix` puts all files under `dev-conventions/`, the layout the README's install commands expect):

~~~bash
git -C ~/Projects/dev-conventions pull --ff-only && \
git -C ~/Projects/dev-conventions archive --format=tar.gz --prefix=dev-conventions/ -o ~/Downloads/dev-conventions-bundle_$(git -C ~/Projects/dev-conventions describe --tags --abbrev=0)_$(date +%F).tar.gz "$(git -C ~/Projects/dev-conventions describe --tags --abbrev=0)"
~~~

   | Place | What | Who updates it |
   |---|---|---|
   | GitHub `peddanet/dev-conventions` (public since v26), clone `~/Projects/dev-conventions` | the source; every bundle version is an annotated tag `vN`, `main` = newest tag | the user, with Claude's patch archive (`git am`, `--ff-only`, tag, push) |
   | Tarball `dev-conventions-bundle_vN_<date>.tar.gz` in `~/Downloads` | `git archive` of the tag; never checked into the repository | made on demand with the command above |
   | Artifact slug `18895617-17b2-44d0-bf80-506b19c49d49` | all text files of the newest tag (scripts as `.txt`; the host refuses archives and PDFs) and a SHA-256 page | Claude republishes it after every new tag and says so |
   | Account skill `dev-conventions` | a byte copy of `skill/SKILL.md` of the newest tag | Claude proposes it after every new tag, the user saves it; never edited directly |

6. **Keep the bundle in sync (v28, v29).** The repository is the only source. No chat changes this skill directly; a chat that needs a new rule writes a copyable block "For the dev-conventions bundle (vN+1)" that the user hands to the chat building the next version. A bundle version is done only after all four steps: (1) patch archive with every touched file - handover `docs/dev-conventions-handover.md` and, as the last step before the commit, `docs/dev-conventions-handover.pdf` built from it with `docs/build-pdf.sh`, `skill/SKILL.md`, README "New in vN", scripts, templates, tests, manifests via `manifests/make.sh`; (2) user applies it (`git am`), `scripts/check.sh` green, annotated tag `vN`, push; (3) artifact republished from the tag; (4) account skill renewed from `skill/SKILL.md` of the tag (proposal card, the user saves). Since v29 handover Markdown and PDF carry no version in their names (git and the tag version them, the version stands in the document) and are committed together; `build-pdf.sh` writes the SHA-256 of the Markdown into the PDF's subject field and `tests/test_handover_pdf.py` fails while the PDF names another Markdown - never build or deliver a handover PDF from anything but the committed Markdown; a download copy is named `dev-conventions-handover_vN_<date>.pdf`. `tests/test_versions.py` keeps skill version, handover version, README section and the reference SHA-256 values below consistent.

Reference SHA-256 (handover v35; v35 added `templates/autostart.desktop` and its test - no file that projects copy byte for byte changed; v34 changed `templates/fork/check.sh`, `templates/fork/own_gates.py` and their tests - no file that projects copy byte for byte changed; v33 added `templates/docs_*.py`, `templates/build_docs.sh`, `templates/test_docs_current.py` and `manifests/docs.sha256` (chapter 16) - no file that projects copied byte for byte before changed, `tools/bundle.sha256` stays; v32 changed only texts (chapter 15, design and architecture) - no file that projects copy byte for byte changed; v31 changed only texts and `templates/fork/` (wording rule in the fork scan, `own_gates.py`) - no file that projects copy byte for byte changed; v30 changed only texts and added `templates/fork/` and `tests/test_fork_gates.py` - no file that projects copy byte for byte changed; v29 changed `tools/answers.sh` (keys `REVIEW`, `SIGN`), both `release.sh` variants (review before the merge, signed tags) and both release test files - projects copy them byte for byte, `tools/bundle.sha256` from the new manifest; v28 changed both `release.sh` variants (no install question without `./install.sh`; GitHub: last progress line of a finished CI job), `tests/test_release_tools.py` and `tests/test_release_tools_github.py`, `reference/mediatools-apply-release.sh` (`--resume`/`--abandon`), and adds `templates/install.sh` - projects copy the changed `release.sh` and its tests byte for byte, `tools/bundle.sha256` from the new manifest; v27 changed only the repository's own gates; v26 only texts; v23 both release.sh variants, `templates/check.sh` and `templates/check-cache.sh`): `tools/release.sh` cebb2376d64bc1743ff381872368be709f33b154987328899217e3be0802e304; `tools/github/release.sh` ef8bd7d812f95c57a768661c3ebb7bc25cbf8f1301e61c6e83d3d29690bd2336; `tools/answers.sh` 40c2f7b5f424ee807745b0d94d6598936f938f8dbf9a3100f9ae71d5d7661242; `tools/same-code.sh` 1b5c1219ecb154da73f642b383c36f1915b0d73ced3909b2ad0e3ded8ebe9b6b; `tools/review.sh` befd14254926254e9934893427215b83119d65970e273ad8b08bcb1cfb03d9c0; `tools/output.sh` 84f4b53ca2f79c3b4c8d7f556a11d04115bdd7685094a1325a802d2f45f60db1; `templates/output-demo.sh` 98bf2ea27eac6e628096a580a215eb3f38bcbba7bc4a351fdeeda0aa2bb4f3cc; `templates/check.sh` 7e6e5e6d03c05096ab315b11550f270b9a07c9457b7207c4784a60392ad3d8d7; `templates/check-cache.sh` 01bcfc815857eaf164088ec0f56fbd0deafb2da1f76bc12a8e7b2ca66e533ece; `templates/pytest_progress.py` e67ecdd86431dcfe20e45c666e3f714c249b8fcde9ac40f9327d6b9feb3fec18; `templates/bundle_tests.py` 6d03dd0e7fa78376f9bd96d63ee5305345e212b1167b069b8d47b5e714f30884; `templates/ci.yml` 04f0cd0c4d87b9487a095929ac0d72a7157aae990686644a174423967e14f56e; `reference/mediatools-apply-release.sh` 0216de37741fba893a511564ad97c272ae7e1b7f936a4db505cdf4f6efde02f6; `docs/dev-conventions-handover.md` f04d66d179fa714641d52d6f6273f4dae18c2b73a166d5ea61a27b8a73a645f6; `templates/install.sh` after the project block ebc64883d9d0d32bf558737c0a27f971b516607e5c5392c6447756b6c05b168e.

## 1. Directory layout (XDG)

Pattern: `<base directory>/<tool>/<sub-folders>` - category first, then tool (`~/.local/state/<tool>/`, not `~/.local/<tool>/state/`).

| Purpose | Path |
|---|---|
| Source (git checkout) | `~/Projects/<tool>/` |
| Installed release (venv) | `~/.local/share/<tool>/venv/` |
| Shell command (link into venv) | `~/.local/bin/<tool>` |
| Config (no secrets) | `~/.config/<tool>/<tool>.ini` |
| Secrets (tokens, cookies, passwords) | desktop keyring via Secret Service (section 1e); fallback `~/.config/<tool>/secrets.ini` (600) |
| Privacy lists | `~/.config/<tool>/privacy/denylist.txt`, `allowlist.txt` |
| State (DB, logs, history) | `~/.local/state/<tool>/` |
| Cache (re-creatable) | `~/.cache/<tool>/` |
| GUI menu entry / icon | `~/.local/share/applications/<tool>.desktop`, `~/.local/share/icons/hicolor/scalable/apps/<tool>.svg` |
| Start at login (only if needed) | `/etc/xdg/autostart/<tool>.desktop` (root, 0644; section 1j) |
| Small unversioned scripts | `~/scripts/` |
| Downloads, patches, hand-over archives | `~/Downloads/` |
| Temporary work | `mktemp -d` (under `/tmp`) |

Rules: code reads `XDG_*_HOME` (unset/empty/relative -> default); everything under version control is installed, never run from `~/scripts`; cache must be expendable; secrets in the keyring (section 1e), never in the repo, never in a data/archive folder, never in `<tool>.ini`; a new `~/.local/bin` needs one logout/login; backup = `~/Projects/`, `~/.config/<tool>/`, `~/.local/share/<tool>/` without `venv/`, `~/.local/state/<tool>/`, `~/scripts/` (skip `~/.cache/`, rebuild venvs with `install.sh`); a new version moves old-layout files on first start, never overwrites, reports every move, removes emptied folders.

**Nothing loose in `~`.** No command, script or instruction writes files at the first level of the home directory (e.g. never `-o ~/<tool>-src.tar.gz`). Downloads, deliveries, hand-overs -> `~/Downloads/`; temporary work -> `mktemp -d`.

## 1a. Repository completeness

A fresh copy of the repository (clone or unpacked archive) must be enough to develop, test, release and install the tool. Binding for every project:

- **Every file the program needs at run time is in the repository** as a real file, never only generated into `~/.local`, `~/.config` or embedded as a string in code: icons (`src/<package>/data/<tool>.svg`, declared as package data in `pyproject.toml`), templates, helper scripts, desktop files. Code reads them from the package; installers copy them.
- **Only private data stays out**: files the user creates while using or developing (deny list, allow list, real config, snapshots, logs, secrets).
- **Every file that lives outside the clone has a sample in `examples/`** with invented content (Lorem ipsum, `/home/USER`): `config.ini.sample` (identical to the built-in template), other `*.ini.sample`, `privacy/denylist.sample.txt`, `privacy/allowlist.sample.txt`, demo data. A test keeps each sample in step with the code (template equality, parser accepts it, lists hold terms).
- **Images belong with their source**: screenshots from demo data, the GitHub social preview as `docs/images/social-preview.png` (1280x640, PNG/JPG/GIF under 1 MB) plus its source `social-preview.svg`.
- **Developer documentation (CONTRIBUTING.md) contains a table "local files of a developer"**: path on the machine, who writes it, sample in the repository, what it is needed for; plus the copy command for the privacy lists (`cp --update=none` from the samples (not `cp -n`: coreutils 9.4 warns, 9.2+ fails on skip), `chmod 600`) and a link to the explained XDG folder layout (`.config`, `.local/state`, `.local/share`, `.cache`) in the user guide.
- When Claude finds a file that is only generated or only local, it says so and proposes moving it into the repository.

## 1e. Secrets in the keyring

- Every secret (API token, session cookie, bearer token, password) is stored with the Python package `keyring` (Secret Service backend: GNOME Keyring/KWallet, needs `secretstorage`): `keyring.set_password("<tool>", "<platform>:<account>", value)`, read with `get_password`, removed with `delete_password` only on explicit user request.
- Commands: `<tool> secret set <platform>` (reads the value from a hidden prompt or stdin, never from an argument - arguments land in shell history and `ps`), `<tool> secret check <platform>` (says present/missing and, if possible, valid/expired - never prints the value), `<tool> secret forget <platform>` (asks `[y/N]`). The GUI offers the same (CLI/GUI parity).
- No keyring backend (headless, SSH without session bus): fallback `~/.config/<tool>/secrets.ini`, mode 600, created with `os.open(..., 0o600)`; the tool prints a yellow `!` note saying the secret lies unencrypted in that file. Never a silent fallback.
- Migration: a new version finds an old secret (config file, archive folder), writes it into the keyring, reads it back to verify, then moves the old file with `LC_ALL=C mv -v --backup=numbered` into `~/.local/state/<tool>/migrated/` (nothing is deleted) and reports every step.
- Logs, error messages, manifests and test output never contain a secret; tests use a fake keyring backend (`keyring.set_keyring(...)` with an in-memory backend), never the real one.

## 1f. Third-party upstream tools (mirror, pinned version, update notice)

A tool that drives an external program or library it does not own (gallery-dl, yt-dlp, an npm tool, ...) stays usable when upstream disappears or breaks. Reference implementation: a private download tool of the owner, 3.4.0 (`upstream.py`, `pins.py`, `mirror.py`, `toolsetup.py`).

- **Pull mirror on the internal Forgejo**: every upstream source repository is a pull mirror on the own Forgejo (`root/<upstream-name>`, private, interval 24 h), created once with `POST /api/v1/repos/migrate` (`"mirror": true`, `"service": "git"`). The mirror follows the place of active development (gallery-dl: Codeberg, not the GitHub copy); when upstream moves, the mirror URL moves too.
- **Prune off, explicitly**: Forgejo/Gitea create pull mirrors with prune ON by default (`EnablePrune` default true; `git fetch --tags --prune`), which deletes branches and tags that upstream deleted. Switch it off right after creating: `PATCH /api/v1/repos/<owner>/<repo>` with `{"enable_prune": false}`; the API does not report the value back, check the checkbox in Settings -> Mirror settings. Even with prune off a force push upstream rewrites the mirror's branches - the kept packages below are the real protection.
- **Local working mirror**: below `~/Projects/<upstream>-mirror` (`<upstream>.git`, `packages/`, `mirror.json`), fetched with `git fetch --no-prune --tags <source> +refs/*:refs/*`; git runs with `GIT_TERMINAL_PROMPT=0` (stored credentials only; a source that needs a password fails at once and the next one is tried). Nothing is ever deleted.
- **Sources with fallback**: own Forgejo mirror first, the upstream original second. Settings: base address of the own mirrors (type `opturl`; credentials in the address are refused) and the source mode `auto|internal|origin`; a one-off explicit source per command (`--url`).
- **Pinned version**: exactly one version per upstream, in one place (`pins.py`), never "latest" automatically. Raising a pin is a normal release of the tool with its CHANGELOG entry, after a trial run.
- **Installable packages kept**: after every installation from the registry the packages of the pinned version are kept in `packages/` (Python: `pip download --only-binary=:all:` of the package and its dependencies - they fit the Python version of the tool environment; npm: the built `.tgz` plus the tag's lock file). Install order when the registry fails: registry -> kept packages (no network) -> release tag of the local mirror from source. The tool's setup command keeps an option to force the mirror path (e.g. `setup --from-mirror`).
- **Update notice, not update**: status, doctor and setup check compare the pin with the newest release tag in the local mirror and show the changelog entries since the pin that concern the tool's platforms (topic as a word, e.g. the name of a platform); entries that look like the fix of an error line from the own run logs of the last 90 days come first (a quoted phrase of the entry found in the error line, or at least two shared significant words or HTTP codes; bracketed tags and URLs do not count; entries about other parts of the upstream are never offered as a fix). A `notes` command lists everything. The status points out a local mirror older than 7 days. The decision stays with the user.
- Documentation: the user guide explains the setup of the Forgejo mirrors (including prune off), the notice and how a pin is raised; the developer guide shows the chain registry -> kept packages -> Forgejo mirror -> upstream.

## 1g. Forks of other people's projects (v30, handover chapter 14)

Reference: fork `peddanet/pivot` of `Sigma-studios/pivot` (Rust), 2026-12-12.

- **Upstream's rules win.** First read upstream's `CONTRIBUTING`, PR template, CI workflow and commit style. Nothing of the conventions enters a pull request (no `tools/`, `.githooks/`, own CHANGELOG, README section, reformatting). Still applies on our side: no-reply identity, English, wording rule, feature branches, patch archives, loud command chains, privacy and security check of our own changes. Every deviation is written down.
- **Layout:** `origin` = fork over **SSH** (HTTPS asks for a password on push); `upstream` = original, `git remote set-url --push upstream DISABLED`; `feature/<name>` and `hotfix/<name>` from `upstream/main`; independent fixes (security updates) as their own small PR. Fork settings once with `gh api`: merge commits only, delete branch on merge, issues on, **Actions on before the first push** (off in a new fork); no branch protection on the fork's `main`.
- **Gates on an orphan branch** `tooling/gates`, worktree `~/Projects/<repo>-gates`, `git config core.hooksPath ~/Projects/<repo>-gates/hooks`. Templates `templates/fork/check.sh` (edit only the project block: `UPSTREAM_REF`, `TOOL`, `MARKER`; `run_gate` = upstream's CI commands), `templates/fork/fork_privacy_scan.py` (as `privacy_scan.py`), `templates/fork/own_gates.py` (v31), `templates/fork/pre-push.sh` (as `hooks/pre-push`), `tools/output.sh`, `.gitignore` with `__pycache__/`, `*.pyc` and `.venv/`. `check.sh` checks the main worktree and unsets `GIT_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE`, `GIT_PREFIX` (a hook inherits them).
- **Upstream without checks (v31):** `UPSTREAM_CHECKS=no` in the project block of `check.sh` - our gates on our own lines only: `own_gates.py <gate>` (pycodestyle and pylint at line length 120, mypy `--ignore-missing-imports --follow-imports=silent`, bandit, shellcheck) on the files changed since the merge base, only findings in added lines count (a new file is ours in full; upstream's findings are only counted in the result line), upstream's code is never reformatted; tests = `TESTS` or SKIP "the project has no tests"; no coverage threshold; checkers from `PATH` or `.venv/` of the gates branch (in its `.gitignore`); `TOOLCHAIN` names the version command of the cache key.
- **Gates in a fork:** privacy `--tool <tool> --own-since upstream/main` (shared + project lists only; added lines since the merge base, own commit messages and identities; orphan branch scanned whole; since v31 also the wording rule on those lines and messages); shell; format = `git diff --check` (upstream's formatter, not ours); lint/types/tests = upstream's CI commands; security = `cargo audit` (or the language's equivalent), **new** advisories fail, inherited ones are notes and become their own PR; coverage not measured where the code needs a running system. `cargo audit` writes log warnings to standard output, into its JSON report (`2>/dev/null` does not help); an unreadable CA certificate in the system store is a typical cause. Since v34 `json_report KEY COMMAND...` in `check.sh` skips log lines and shows the raw output when there is no report; for another language only command, key and the line that takes out the IDs change. Certificates are public: install your own CA readable for everyone (`sudo install -m 0644 <ca>.crt /usr/local/share/ca-certificates/ && sudo update-ca-certificates`; sudo because folder and store belong to root); fix an existing one with `sudo chmod 0644` after checking it holds no private key. Raw output: `cargo audit --json --file Cargo.lock 2>/dev/null | head -c 600`.
- **Deliveries:** patch archives with `base=upstream/main` or `base=origin/<branch>`; the gates branch as `git bundle` (incremental `<old>..tooling/gates`); issue and PR texts as Markdown files, published by the owner with `gh pr create --repo <owner>/<repo> --head peddanet:<branch> --body-file` and `gh issue create --body-file`.
- **Contributing:** build on the fork first, then an issue (changes, tests and what was not tested, changed defaults, one PR or several); a behaviour change for every user is an option whose default is upstream's current behaviour; the feature PR follows the answer.

## 1h. Design and architecture (v32, handover chapter 15)

- **Published interfaces** = what a user, a script or another tool relies on: command-line options and arguments, exit codes, formats of config, state and log files, `patch.info`, `install.conf`, `release.conf`, names importable from the package's `__init__.py`. Defined before the implementation, only extended in a compatible way; a breaking change is `major` (section 3); a new release reads old state and config files. Everything else is internal and may change while the module's tests pass.
- **Module boundaries:** each module hides one design decision (file format, external program, storage, protocol). Other modules use only its public names (leading underscore = private); no module reads or writes another module's files or data structures directly.
- **Dependency direction:** core logic does not import the command line, the GUI, the file system layout, the network or the keyring; input and output live in thin outer modules that call the core. No import cycles.
- **Testability by design:** every module can be tested alone; clock, file system paths, subprocesses, network and keyring are passed in or replaceable (parameter, fixture, fake backend); no hidden global state.
- **Interface first:** a new module starts with signatures, docstrings and the tests of its contract (public names only); the implementation follows.
- **Design metrics (rule, no gate of its own):** the defaults of pylint's design checker are never raised in `pyproject.toml`: branches 12, statements 50, arguments 5, locals 15, returns 6 per function, attributes 7 per class (pylint 4.2.0). An exception applies to one function or class, never a whole file, with its reason in the same line; one without a reason from before v32 gets it when its file is next changed.
- **Architecture decisions:** every load-bearing decision gets `docs/decisions/NNNN-<subject>.md` (context, decision, consequences, alternatives not chosen); never rewritten, a later record names the one it replaces.
- **Changes to existing, tested modules** - owner and Claude alike, in this order: 1. discussion before any code (why, which published and internal interfaces, which alternative leaves the module untouched - new module, extension, adapter -, what can break; the owner decides); 2. limited scope (agreed files and functions listed, nothing else touched, no refactoring, renaming or reformatting on the way; further findings are proposals); 3. existing tests stay unchanged and pass (changing or removing one is an item of its own with a reason and the owner's agreement; new behaviour gets new tests); 4. review (the delivery names every touched existing module and the reason; `tools/review.sh` before the merge, `REVIEW=gate` for such a change).

## 1i. Documentation in step with the code (v33, handover chapter 16)

- **The documentation of a commit belongs to the code of that commit, and a test proves it.** `tests/test_docs_current.py` runs in the gate `tests` (so it blocks locally, in the pre-push hook, in `release.sh` and in CI; deliberately no eighth gate, `docs/decisions/0001` of the bundle). Checks: `generated` (generated files equal their generator), `names` (modules, public classes, commands, options in their reference document), `keys` (every key of the configuration sample stands as code in the user guide), `images`, `pdf` (built from the committed sources), `titles` (no release number or date in living documents), `links` (relative links and anchors in `docs/*.md`, `README.md`), `change`.
- **Rule about a change:** a change that adds lines under `### Added` or `### Changed` also changes a file below `docs/` or `README.md` and adds or names a decision record. Exceptions as comments on a line of their own below the entry in `CHANGELOG.md`: `<!-- docs: none - <reason> -->`, `<!-- decision: 0007 -->`, `<!-- decision: none - <reason> -->`; the same answers in `patch.info` (`docs=changed|none - <reason>`, `decision=<NNNN>|none - <reason>`). A `### Fixed` line asks for nothing; a fix that changes what the documentation says belongs under `### Changed`.
- **Files:** `templates/docs_project.py` -> `tools/docs_project.py` is the only one edited per project (documents, references, command line, `generated()`); `docs_state.py`, `docs_names.py`, `docs_links.py`, `docs_change.py`, `build_docs.sh` -> `tools/` and `test_docs_current.py` -> `tests/` byte for byte (`manifests/docs.sha256` -> `tools/docs.sha256`). `tools/build_docs.sh` builds only what changed, `--check` only lists, `--all` builds everything.
- Generators do not depend on Python version or release and return their text without writing; images are compared by source hash; PDF options stand in the front matter. Whether a sentence is still true stays a matter of the review. Forks get none of this.

## 1j. Start at login with an encrypted home (v35, handover chapter 2, rule 16)

- systemd turns autostart entries into user units when the user instance starts; with fscrypt the home can still be locked then. An entry only in `~/.config/autostart` does not count as "starts at login". A tool that must start at login installs `/etc/xdg/autostart/<tool>.desktop` (root, 0644).
- **`Exec=` never names a file of the home folder**: the generator looks for the program of `Exec=`/`TryExec=` at the same moment and leaves the entry out when it is missing (systemd 255, tested). Form: `Exec=/bin/sh -c "exec ~/.local/bin/<tool> <arguments>"`, no `TryExec=`, no `Path=` into the home. Template `templates/autostart.desktop` -> `src/<package>/data/autostart.desktop`, test `tests/test_autostart_template.py`.
- `<tool> autostart` compares package file and installed file and prints the command; neither the tool nor `install.sh` calls `sudo`: `sudo install -m 0644 <path of the entry> /etc/xdg/autostart/<tool>.desktop` (sudo because the folder belongs to root). An old entry of the same name in `~/.config/autostart` moves to `~/.local/state/<tool>/migrated/`.
- Check after the next login, never assume: `systemctl --user list-units --all 'app-*@autostart.service'` (a hyphen in the name is escaped as `\x2d`). The file stands in the table "local files of a developer" and in the backup list. User units in `~/.config/systemd/user` have the same problem.
- Look for the cause on the machine: `loginctl show-user "$USER" -p Linger` (a user manager started at boot) and the order of `pam_fscrypt.so` before `pam_systemd.so` in `/etc/pam.d/common-session`.

## 1b. Everything in English

Every project is English only: dialogs, questions, messages and log lines of every program and script, documentation, commit messages, comments, names of variables, functions and files, test data. Yes/no questions end in `[y/N]` (`j` still accepted). The conversation with the user is German; nothing German goes into a repository. Claude checks touched projects for German and reports it as a finding.

## 1c. One look for the console output

Every program and script (`check.sh`, `release.sh`, `<tool> update`, the tool where it reports steps) prints like the binding format template `templates/output-demo.sh`, using the shared library `tools/output.sh` (bundle `tools/`, until v15 `templates/`; copied as `tools/output.sh`, sourced: `title`, `stage`, `pass`, `fail`, `skip`, `info`, `detail`, `note`, `bar`, `ci`, `timing`, since v21 `attention` before every question) (`bash templates/output-demo.sh`, `--fail`, `NO_COLOR=1`): cyan block titles `══ <title> ══` of one width; stages `▶ [n/7] <name>  <tool, short>`; one result line per stage - green `✔ PASS`, red `✘ FAIL`, yellow `– SKIP` - with one fact and the duration on the right; dim details, yellow `!` notes; test progress bar (percent, count, elapsed, running module - up to v20 the slowest module so far) and the slowest tests; in CI one line per change of a job/step, heartbeat at most every 2 min; time measurement and a result block (`DONE`/`FAILED`, what is unchanged, undo command). Colours: never with `NO_COLOR` (wins over `FORCE_COLOR`), else with `FORCE_COLOR` or a terminal; log files plain text. A script whose `tools/output.sh` is missing stops with exit 2. Since v15: `templates/check.sh` (copy as `tools/check.sh`; `--fast`, `--only <gate>`), `templates/pytest_progress.py` (copy to `tools/`, load from `tests/conftest.py`; `PYTEST_PROGRESS=0` off), `templates/ci.yml` (GitHub: job `gates (<python>)`, one step `gate: <name>` per gate; since v17 each tree is gated once: gates on pull requests into `main`/`develop` only, a tag gets only the job `release-check` (tag on `main`, tag = version), no run on branch pushes, `workflow_dispatch`, pip cache - per-gate steps give finer messages, never more runs), GitHub `release.sh` watches the checks itself. Since v16 both `release.sh` variants, `same-code.sh` and `review.sh` print in the look (red `✘ <script>:` stops on stderr, `!` notes, result block `DONE`/`FAILED`); the tag release check uses the same watcher. Still plain: the projects' update command.

**Work in units (v24)** (`bash templates/output-demo.sh --units`): a program that works on a list of units (files, downloads, archives) 1. announces the list with a heading that says what happens to it (`Analysing 5 file(s) with <model> on <machine>`) and the numbered items; 2. names each unit *before* its progress with number and total (`File 2/5  <name>`), progress lines below it - never a bare `sending file`; 3. ends each unit with one result line: outcome, essential fact, duration (`done: <title>`, `failed: <reason>`, `skipped, empty file (0 bytes)`); 4. ends the run with counts per outcome and total time (`Result: 3 done, 1 failed, 1 skipped - 15:40 total`) in the result block; 5. an error names the cause the tool received, for a failing helper its last lines of error output ("moov atom not found" behind "the video duration cannot be read").

## 1d. Showcase and a public bundle (v26)

- The bundle is **public**. Nothing in it, in a public project or on the profile may hint at private content, hosts, folders or one tool's private notes. Before every push of the bundle its own gates run (`scripts/check.sh` via `.githooks/pre-push`: privacy with `scripts/privacy_scan.py` reading `~/.config/dev-conventions/privacy/` and every `~/.config/<tool>/privacy/` deny and allow list, shell, tests). Never `--no-verify`.
- **The bundle checks itself (v27)**: `scripts/check.sh` runs the seven gates of section 4 over `scripts/`, `templates/`, `tests/` (bandit over `scripts/` and `templates/`; tests without coverage threshold, most code under test is shell) with `.venv` from the extra `dev` of its `pyproject.toml` (no package; setup `python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'`), `TEST_WORKERS`, `--dist load` and the check cache; `tests/conftest.py` loads `templates/pytest_progress.py`. Before delivering a bundle change, Claude runs it (with a placeholder deny list) and once with `FORCE_COLOR=1 CI=true`.
- **One shared list for all projects (v29)**: every project's privacy scan reads `~/.config/dev-conventions/privacy/denylist.txt`, `allowlist.txt` and `sources.txt` in addition to its own `~/.config/<tool>/privacy/` lists (union; a project list never removes a shared term). Terms that concern every project live there once. Never a single ambiguous word as an allowed phrase.
- **Private term sources (v27)**: the bundle's privacy scan also reads `~/.config/dev-conventions/privacy/sources.txt` (sample `examples/privacy/sources.sample.txt`): `folders PATH [except NAME,NAME]` = the names of the folders directly below PATH are terms (a media tool's own scan derives terms that way), `list PATH` = one more term file (a tool whose lists are not in `~/.config/<tool>/privacy/` yet). Reported by line, kind and count, never by path; an unreadable source fails the scan (exit 2). Terms a tool takes from its configuration are entered by hand in the bundle's deny list. Never name private places or tools in the public bundle.
- Every project README has, directly below the introduction, `## How this project is built`: the CI badge (GitHub), a Mermaid diagram feature -> gates -> develop -> release -> tag, a VHS recording of `tools/check.sh` (`docs/images/check.tape` from `templates/showcase.tape` -> `vhs docs/images/check.tape` -> `docs/images/check.gif`), a link to https://github.com/peddanet/dev-conventions. Recordings and screenshots use demo data only; the project's privacy scan lists `.tape` as text source of images (like `.svg`, `.mmd`).

## 2. Branching (git-flow, no release branches on Forgejo)

| Branch | From | Into | Purpose |
|---|---|---|---|
| `main` | - | - | releases only; every release an annotated tag `vX.Y.Z` |
| `develop` | `main` | `main` | integration of finished features |
| `feature/<name>` | `develop` | `develop` (rebase + `--no-ff`) | one change |
| `hotfix/<name>` | `main` | `main` + `develop` | urgent fix of the released version, always a patch |

- Features may be collected on `develop` before a release. After every release from `develop`: `main`, `develop` and the tag are bit-identical (equal tree hashes).
- A hotfix must never carry unreleased `develop` features: `git switch -c hotfix/<name> main`.
- No manual commits on `main` or `develop`; they change only through `tools/release.sh`.
- Pre-push hook `.githooks/pre-push` (once per clone: `git config core.hooksPath .githooks`) runs all gates. Never `--no-verify`.
- **Integration per transition (v24)**: feature -> develop: owner rebases, then merge commit (`--no-ff`), with contributors via PR reviewed by the repository owner; develop -> main: merge commit `<tool> X.Y.Z: <message>` + tag, only `release.sh`; main -> develop after a release: fast-forward; hotfix -> main: merge commit; main -> develop after a hotfix: fast-forward if develop holds nothing new, else merge commit. Never squash, never GitHub "rebase and merge".
- **One owner per feature branch (v24)**; the owner keeps it current by rebase (`git fetch origin && git rebase origin/develop`, again before the PR), never merges develop into it (GitHub: only "Update with rebase"), pushes his own branch with `git push --force-with-lease`; never a forced push to `main`/`develop`. An outdated PR is not merged ("Require branches to be up to date"): rebase, push, the same PR runs its checks again. Reviews only on PRs into `develop` (authors cannot approve their own PR).
- **Foxtrot merges forbidden (v24)**: merge commit with the previous `origin/<branch>` as second parent (commit on develop, push refused, merging `git pull`, push) - the first-parent line then runs through the local commit and the server's features drop out of `git log --first-parent`, `revert -m 1`, `bisect --first-parent`. Prevented by: no commits by hand on `main`/`develop`, `git pull --ff-only` there, `release.sh` starts from origin and publishes nothing when origin moved; an unpublished own commit after a refused push: `git pull --rebase`, never a merging pull.
- **Git identity**: every clone and the global config use `peddanet` / `2825623+peddanet@users.noreply.github.com` (never a real address or host name in a commit). Merge commits made by GitHub take the GitHub profile name as author.

## 3. Version and changelog

- Single source: `src/<package>/__init__.py` (`__version__ = "X.Y.Z"`); `pyproject.toml` uses `version = { attr = "<package>.__version__" }`. No `VERSION` file. Never edited by hand - `release.sh` computes it from the newest tag on `main`.
- The effect decides, not the place of the change; several rows -> the highest:

| Part | The change ... |
|---|---|
| `patch` | corrects wrong behaviour; no new option/command; only tests, scripts, docs |
| `minor` | adds something usable; everything that worked still works unchanged |
| `major` | makes something that worked stop working or behave differently |

- Who decides: for Claude's own patches Claude decides part and feature-vs-hotfix (urgent fix while `develop` holds unreleased features = hotfix from `main`; else feature) and writes both into `patch.info`. For the user's own changes `release.sh` asks (empty = minor).
- `CHANGELOG.md`: every change adds `- ` lines under `## [Unreleased]` in `### Added` / `### Changed` / `### Fixed`. Only version headings use level 2 `## [`.

## 4. Quality gates (`tools/check.sh`, `--fast` skips tests)

| Gate | Tool | Pass |
|---|---|---|
| privacy | `tools/privacy_scan.py` | no local secret/folder name in files, paths, commit messages |
| shell | shellcheck | no finding (`install.sh`, `tools/*.sh`, hooks, bundled scripts) |
| format | pycodestyle | no finding, line length 120 |
| lint | pylint | 10.00/10 incl. Google-style docstrings, line length 120 |
| types | mypy | no error |
| security | bandit | no finding |
| tests | pytest + coverage | all pass, branch coverage >= 90 % |

- Same script locally, in the pre-push hook and in CI. A gate must never pass silently because its input is missing: **without local terms the privacy scan fails** (exit 2); only CI (`CI=true`) skips it. Claude's sandbox needs a placeholder deny list, otherwise its green run claims a check that did not happen.
- **A gate that reads a tool's report (v34)**, in any language: log lines around the report do no harm; without a complete report the gate fails, never "nothing found" (exit codes that mean "checked" listed per tool); on failure it shows the first lines of the tool's standard output and standard error. In the bundle: `json_report` in `templates/fork/check.sh` (JSON) and `templates/fork/own_gates.py` (pycodestyle, pylint, mypy, bandit, shellcheck); all other gates use the exit code alone.
- **The privacy scan checks identities**: author, committer and tagger of the whole history against the terms; every e-mail address must be no-reply (`*@users.noreply.github.com`, `noreply@github.com`, `noreply@anthropic.com`) or stand alone in the allow list. Reference: session-snap 2.1.3 `tools/privacy_scan.py`.
- **Tests never touch the real desktop or session**: own `WAYLAND_DISPLAY` (non-existent name), `XDG_RUNTIME_DIR` and data folders in a temp dir, only dummy processes started by the test; every wait for a child process has a time limit and reports the child's last output (bundled tests: `timeout=300` on every `subprocess.run`).
- **Tests isolate the home directory (v33)**: `HOME` and all `XDG_*` folders point into a temp dir for every test (autouse fixture, handover chapter 5), before the program is imported or started; never a real browser profile, only invented ones.
- **Parallel tests (v21, v22)**: `check.sh` runs pytest-xdist (`-n N --dist loadscope`) on `TEST_WORKERS` workers: `free` (default: threads - rounded 1-min load, min 1; other work keeps its share), `all`, a number (`1` = serial), `ask` (question in a terminal); from env `TEST_WORKERS`/`CHECK_WORKERS`, else the answer files, else free; CI: all runner threads (public 4, private 2); no xdist installed -> serial with a note. Tests with fixed waits must wait for their text with a limit. `loadscope` keeps a module of test functions on one worker; a project whose slow tests are module-level functions with function-scoped fixtures uses `--dist load` (the bundle's own release tests: 91 s serial, 67 s loadscope, 49 s load on two threads). `pytest_progress.py` silences xdist status lines and the fork warning in workers.
- **Answers given in advance (v22, `tools/answers.sh`)**: keys `RELEASE_NOW`, `MERGE_ONLY`, `PUBLISH`, `INSTALL` (yes|no|ask), `REVIEW` (off|show|gate, since v29), `SIGN` (auto|yes|no, since v29), `TEST_WORKERS`; defaults yes, yes, ask, yes, off, auto, free; then `~/.config/dev-conventions/release.conf`, then `~/.config/<tool>/release.conf`, then `release.sh --release-now= --merge-only= --publish= --install= --review= --sign= --test-workers=`; read, never executed; wrong key/value -> exit 2 with file:line; the run prints `answers: ...` at its start; given answers are printed, not asked. Sample `examples/release.conf.sample`.
- **Net time (v22)**: waiting for an answer is never tool time; `check.sh` notes its question's wait in `$RELEASE_WAIT_FILE`, `release.sh` lists it as "Answer to: ..." and ends with "Total (tool)", "Waiting for answers", "Total".
- **Bundle tests skipped while unchanged (v21)**: `tools/bundle.sha256` (= `manifests/<platform>.sha256`) lists the byte-identical bundle files; `tools/bundle_tests.py` (via `tests/conftest.py`: `pytest_plugins = ["pytest_progress", "bundle_tests"]`) skips the listed tests while all match; `CHECK_BUNDLE_TESTS=1` runs them; check `sha256sum -c tools/bundle.sha256`.
- **Each gate once per tree (v23)**: `check.sh` notes every passed gate in `.git/checked-gates` (key: tree of the working copy + Python + package hash + gate) and skips it next time (`SKIP  <gate>  passed before for this tree`), so a stopped run restarts at the first gate not passed; a code change = new tree = all gates; privacy/shell always; `CHECK_FULL=1` all; CI and `--only` never cached; part of `templates/check.sh`, blocks for own check.sh in `templates/check-cache.sh`.
- **Release resume (v23)**: after the local build and the publish answer, `release.sh` notes each step in `.git/release-state` (KEY<TAB>VALUE, never executed); on a failure local main/develop/tag stay and it prints `tools/release.sh --resume` (continue at the step, same commit -> passed GitHub checks and the PR are reused, no new CI) and `--abandon` (undo the local build before publishing; after publishing only forget the state). `--resume` refuses when origin or the local refs moved; a new run is refused while a state exists. GitHub steps: checks, publish, fallback_merge, fallback_tag, tagcheck, mergeback, samecode, install (feature without release: merge_checks, merge_publish); Forgejo: push, install. Red checks because of code: abandon, fix, new run.
- **Until v22: each tree checked in full once** (template `templates/check-cache.sh`): after a full green run `check.sh` stores tree of the working copy + Python version + package hash in `.git/checked-trees`; for a known key only `privacy` and `shell` run again (the privacy scan also reads commit messages and tags) and the script says what it skipped. `CHECK_FULL=1` forces a full run; CI (`CI=true`) always runs in full. Reason: `release.sh` plus pre-push hook ran all gates five times for two trees (session-snap 2.1.1). New projects and migrations add it (Appendix C, item 17).
- **Line length 120, set explicitly** (defaults differ: pycodestyle 79, pylint 100): `pycodestyle --max-line-length=120` in `check.sh` (pycodestyle reads only `setup.cfg`/`tox.ini`, not `pyproject.toml`), `[tool.pylint.format] max-line-length = 120` in `pyproject.toml`.
- shellcheck exceptions only per line with reason: `# shellcheck disable=SC1091  # <reason>`. Missing shellcheck: `sudo apt install shellcheck` (sudo because apt writes to `/usr`).
- `check.sh` activates `.venv` itself (block after the `cd` to project root); instructions do NOT start with `source .venv/bin/activate`:

~~~bash
if [[ -z "${VIRTUAL_ENV:-}" && -f .venv/bin/activate ]]; then
    # shellcheck disable=SC1091  # path chosen at run time
    source .venv/bin/activate
    echo "venv: .venv (activated for this check)"
fi
~~~

- Dev setup once per clone, normal user:

~~~bash
cd ~/Projects/<tool> && python3 -m venv .venv && .venv/bin/pip install -e '.[dev]' && git config core.hooksPath .githooks
~~~

## 5. Installation (`install.sh`, bundle template since v28)

Every project copies `templates/install.sh` as `install.sh` and edits only the project block (`TOOL`, `PYTHON_MIN`, `DEFAULT_REPO_URL` - empty for private hosts, `ALLOWED_SIGNERS`, `PACKAGE_INDEX`, `SYSTEM_PACKAGES` as `command=apt-package`, `POST_INSTALL` as tool arguments with `;` between runs); everything after `# --- end of project block (do not edit below) ---` is identical to the bundle (`sed '1,/^# --- end of project block/d' install.sh | sha256sum` = `manifests/install-body.sha256`).

- One file, downloaded alone or in a clone, run as normal user, never `sudo`. Installs only release tags `vX.Y.Z` (never a working tree) into `~/.local/share/<tool>/venv/`, links `~/.local/bin/<tool>`, checks `--version` against the tag.
- Sources, the first that answers, each skipped one with a note: `--from URL|PATH`; the clone around the file (its `origin`, so only pushed tags); `REPO_URL` lines of `~/.config/<tool>/install.conf` in order (e.g. GitHub, then the Forgejo mirror); `DEFAULT_REPO_URL`; the source of the last install (`install.state`).
- `install.conf` is read, never run: `REPO_URL=` (repeatable), `PACKAGE_INDEX=`, `ALLOW_PUBLIC_INDEX=yes|no` (default no); a wrong line -> exit 2 with file:line.
- Integrity: `git clone --depth 1 --branch vX.Y.Z` into `mktemp -d`; the commit must equal the one `git ls-remote` names. Authenticity: with `ALLOWED_SIGNERS`, `git verify-tag` with `gpg.ssh.allowedSignersFile` must accept the tag, else exit 4 (`release.sh` signs since v29; first download = trust on first use).
- Python packages: `pip --index-url $PACKAGE_INDEX` (never `--extra-index-url`: dependency confusion); PyPI only with `ALLOW_PUBLIC_INDEX=yes`, with a note.
- Missing `git`, `python3-venv`, project packages (`openssh-client` with signers): full `sudo apt install ...` line, exit 3.
- Refuses a foreign file at the link; a venv whose Python vanished moves aside (`mv --backup=numbered`) and is rebuilt; leaves `~/.local/share/<tool>/install.sh` (copy for updates) and `install.state` (source, url, tag, commit, signature, date); runs `POST_INSTALL` (e.g. `desktop-entry`; failure = note). Old-layout moves belong to the program's first start.
- `--list`, `--latest` print only tags (`<tool> update` step 1: `~/.local/share/<tool>/install.sh --latest`, then the same file). Exit codes 0/1/2/3/4. Output functions copied from `tools/output.sh` (a test keeps them identical). Tests: `tests/test_install_template.py` (15, no network).

~~~bash
cd ~/Projects/<tool> && ./install.sh vX.Y.Z && ~/.local/bin/<tool> --version
~~~

## 6. Release process (`tools/release.sh`) - common to both platforms

~~~text
tools/release.sh [patch|minor|major] [-m MESSAGE] [--yes]      (GitHub also: [--merge-only])
~~~

| Current branch | Action |
|---|---|
| `feature/<name>` | rebase onto `develop` -> gates -> integrate into `develop` -> "Build the release now? [y/N]" |
| `develop` | release of collected features; asks part (default minor) and one-line message |
| `hotfix/<name>` | patch release into `main` and back into `develop`; refused if it contains unreleased `develop` commits |
| `main`, other | refused |

A release: version from newest tag on `main` + part; checks `__version__` equals that tag; requires non-empty `[Unreleased]` and message; sets `__version__` and `## [X.Y.Z] - <date>`; runs `check.sh` before any merge (failure restores both files, merges nothing); then the review if `REVIEW` is `show`/`gate`; commit `<tool> X.Y.Z`; merge into `main` with subject `<tool> X.Y.Z: <message>`; annotated tag `vX.Y.Z` with the same annotation, signed per `SIGN`; brings `develop` up to `main`; `tools/same-code.sh` bit-identity check (after a hotfix while `develop` collects features: only `main` and tag); asks before push and before `./install.sh vX.Y.Z`.

**Review before the merge (v29)**: `REVIEW=off` (default) nothing; `show` opens `tools/review.sh <base> <branch>` after the gates (base `develop` for a feature, `main` for a release; once per run); `gate` also asks "Reviewed and OK? [y/N]" - `n` stops before any merge (release: version and changelog restored); a person answers it, `--yes` does not.

**Signed release tags (v29)**: `SIGN=auto` (default) signs with `git tag -s` when `git config user.signingkey` is set, `yes` requires a key (stops before anything is built), `no` never; with `gpg.ssh.allowedSignersFile` set the tag is checked at once with `git verify-tag`. Setup once per user, normal user: `git config --global gpg.format ssh`, `git config --global user.signingkey ~/.ssh/<key>` (private key file, or the `.pub` with the key in the ssh-agent), an `allowed_signers` line `<email> namespaces="git" <public key>` in `~/.config/git/allowed_signers` plus `git config --global gpg.ssh.allowedSignersFile ~/.config/git/allowed_signers`; on GitHub the same public key once more with key type "Signing Key" (an authentication key alone does not verify tags). Signing needs the private key; the public key only checks.

Refused up front: uncommitted changes, `main`/`develop` differing from `origin`, `develop` not containing `main`. Every stop prints the undo command. `-y/--yes` answers all questions and needs `-m` (except `--merge-only`).

Feature (normal case), normal user:

~~~bash
cd ~/Projects/<tool> && git switch develop && git pull --ff-only && git switch -c feature/<short-name>
~~~

~~~bash
tools/check.sh && git add -A && git commit -m "<what and why>" && tools/release.sh
~~~

Release collected features later:

~~~bash
cd ~/Projects/<tool> && git switch develop && tools/release.sh
~~~

Hotfix:

~~~bash
cd ~/Projects/<tool> && git switch main && git pull --ff-only && git switch -c hotfix/<short-name>
~~~

~~~bash
tools/check.sh && git add -A && git commit -m "Fix: <what>" && tools/release.sh -m "<release message>"
~~~

Bit-identity (exit 0 = `Bit-identical: YES`, 1 = `NO` with diff stat, 2 = usage/unknown ref):

~~~bash
tools/same-code.sh main develop vX.Y.Z
~~~

## 7. Git/Forgejo vs. GitHub - the differences

Same command line, same questions, same refusals. Only the integration block differs.

| Aspect | Forgejo (self-hosted) | GitHub with branch protection (e.g. mediatools) |
|---|---|---|
| Script | `tools/release.sh` (bundle `tools/release.sh`) | `tools/release.sh` copied from bundle `tools/github/release.sh` |
| Integration into `develop`/`main` | local `git merge`, then `git push` | since v21: local merges, release commit and tag as on Forgejo; the commit is pushed as a branch, its pull request runs the required checks once, then `git push --atomic` of exactly that commit to `main`/`develop` + tag. GitHub refuses (rule wants PRs) -> merge the PR as up to v20; origin moved meanwhile -> publish nothing, local `main`/`develop` back to origin, start again |
| Gates | `check.sh` locally + pre-push hook | same, plus CI required checks (`gates (3.12)`, `gates (3.14)`) |
| Release branch | none; version commit merged locally into `main` | short-lived `release/X.Y.Z`: carries the locally built commit to GitHub for its checks |
| Back into `develop` | fast-forward or local merge | same push as `main` (same commit); hotfix while develop collects: local merge, second PR checked in parallel; `merge/vX.Y.Z` PR only in the fallback |
| Tag | annotated tag on the local merge commit, pushed | since v21 on the local merge commit too (fallback: on GitHub's merge commit); CI release check tag = version |
| Push question | one question after the bit-identity check: "Push main, develop and vX.Y.Z to origin?" | feature: "Merge <branch> into develop (push, PR, checks)?"; release: "Publish vX.Y.Z (GitHub checks it once, then main, develop and the tag)?"; every question rings the bell and raises a desktop notice (`attention`, `notify-send -u critical` if present) |
| Tools | `git` | `git` + `gh` (logged in: `gh auth login`; works with gh 2.45 of Ubuntu 24.04): `gh pr create`, `gh pr checks <PR> --required` in its plain tab-separated form (only required checks count; never `--json`, missing in gh 2.45), `gh run view --json jobs`, `gh pr merge --merge --subject "<tool> X.Y.Z: <message>"` |
| `--merge-only` | not yet (follows when the Forgejo project adopts `<tool> update`) | yes: feature into `develop` without release |
| Extras | - | after every push polls every `RELEASE_POLL` s (default 5) until GitHub has registered the checks (or the tag's CI run), at most `RELEASE_WAIT` s (default 600), showing every answer of gh and a line every `RELEASE_HEARTBEAT` s (default 30) while it waits, then watches them without limit (one line per change of a check; since v28 a job that finishes after it was seen running gets one last line - full bar after success, else the steps that ran - with its duration, before its pass/fail; one progress line per CI job when its step changes - bar of finished steps, done/total, running step, seconds since the job started - repeated every `RELEASE_HEARTBEAT` s; failed log of a red check via `gh run view --log-failed`; the tag's CI run the same way); `gh pr create`/`gh pr merge` retried 5 times, `RELEASE_RETRY_PAUSE` (default 10 s) apart, stop when no PR number; prints the duration of every step and a summary "Time measurement release.sh" at the end, also after a stop; `tools/after-install.sh vX.Y.Z` after install if present |
| Tests | `tests/test_release_tools.py` (24 tests) | `tests/test_release_tools_github.py` -> copy unchanged as `tests/test_release_tools.py` (51 tests, fake `gh` like gh 2.45, origin can refuse direct pushes (`FAKE_PROTECT=1`), parallel push (`FAKE_GH_MOVE`); all release tests set `NO_COLOR=1`) |
| Status | in use | session-snap 2.2.1 released with v21: one CI run (63 s), direct push of the checked commit accepted by GitHub; v22: answers given in advance, net time; v23: resume |

GitHub settings for v21 (by hand, per repository; Appendix C item 35): classic protection of `main`/`develop` WITHOUT "Require a pull request", required checks `gates (3.12)`/`gates (3.14)` with source GitHub Actions (any source = anybody with write access can fake a status), `enforce_admins` on, no force push, no deletion; for collaborators a ruleset "review by owner" (PR + 1 approval) with bypass "Repository admin - always". 0 required approvals protect against nobody. Since v24 also (they blocked the v23 release of filetag twice): "Require linear history" **off** on `main` and `develop` (merge commits are the method); repository settings "Pull Requests": "Allow merge commits" **on**, "Allow squash merging" **off**, "Allow rebase merging" **off**; "Require branches to be up to date before merging" **on**.

**At most three tags per push**: GitHub creates no push event (no workflow) when more than three tags are pushed at once; after recreating a repository push branches first, then tags in groups of at most three.

Consequence: `<tool> update` step 2 with `release=none` calls `tools/release.sh --merge-only` - on a Forgejo project this only works once the Forgejo variant has `--merge-only`. Point this out instead of assuming it works.

## 8. Review with Beyond Compare (four-eyes)

Every delivery from Claude is reviewed before release: `.patch` in BC Text Patch view; tarball via Folder Compare; applied branch via `tools/review.sh <base> <branch>` (left = old, right = new), never `git difftool --dir-diff` (anonymous `left`/`right` temp folders, symbolic links into the working tree on the right side).

~~~bash
tools/review.sh main feature/<name>
~~~

Since v29 `release.sh` can open it itself before the merge (`REVIEW=show|gate`, section 6); default off.

`review.sh` prints ref, short hash and subject of both sides and the diff stat, announces "Opening Beyond Compare", copies both refs as real files into `left_<ref>@<hash>` / `right_<ref>@<hash>` under a new `mktemp -d` folder (temporary index; working tree untouched) and passes `-lefttitle=` / `-righttitle=`. Same tree -> "No difference", nothing opened. Beyond Compare return codes below 100 are comparison results, 100+ errors. Needs `bcompare` in `PATH`.

## 9. Working with Claude: patches

1. Rebuild base: unpack archive, `git init`, one "base" commit on `develop`; base tree must equal user's `develop^{tree}`.
2. Work on `feature/<name>` or `hotfix/<name>`; run real `tools/check.sh` (incl. shellcheck) in a venv for every Python version of the CI matrix.
3. `git format-patch -o out/ develop..feature/<name>` (not `diff -Naur`: format-patch keeps author, message, file modes; `git am` fails loudly instead of half-applying).
4. Verify: `git am` on a fresh clone of the base, compare with working copy; scan for private terms.
5. No version number in patches; code, tests, CHANGELOG under `[Unreleased]` only.
6. Patch archive, named after the branch, never after a version:

~~~text
<tool>-<kind>-<name>.tar.gz          kind = feature | hotfix
  <tool>-<kind>-<name>/
    patch.info
    0001-<subject>.patch ...
~~~

`patch.info` (`key=value`): `branch`, `base` (`develop`|`main`), `base_tree`, `tree`, or instead `blob=<path> <hash before> <hash after>` per file when only some files were known; `release` (`patch`|`minor`|`major`|`none`); `message` (one line); since v33 `docs` and `decision` (section 1i). After `release=none` the next patch can be built on the predictable merged tree; after a real release ask for the new tree hash (date in CHANGELOG makes it unpredictable).

Apply chain pattern (file-level guard prints why it stops):

~~~bash
cd ~/Projects/<tool> && git switch develop && git pull --ff-only && { test "$(git rev-parse develop:<path1> develop:<path2> | paste -sd' ' -)" = "<blob1> <blob2>" || { echo "STOPP: develop differs from the patch base" >&2; false; }; } && git switch -c feature/<name> && git am ~/Downloads/<patch-file>.patch && git rev-parse HEAD:<path1> HEAD:<path2>
~~~

`git am --abort` undoes a failed application. If the patch changes `tools/release.sh`, the new script runs from the feature branch.

## 10. `<tool> update` (two steps, at most one question)

Step 1 (everyone): compare installed version with newest tag via `git ls-remote`; newer -> install, check `--version`, ask a running long job to switch. Step 2 (developer, needs clone): patch archive in `~/Downloads` -> show branch/part/message, ask once "<branch> apply and publish as <part>? [y/N]" -> guard base = origin and `base_tree`/blobs -> `git switch -c <branch> <base> && git am` -> guard `tree`/after-blobs -> `tools/release.sh <part> -m "<message>" --yes` (`release=none`: `--merge-only --yes`) -> move archive to `<data>/releases/`. Several archives: oldest first, run ends after the first that releases. Since v24: an archive whose `tree=` is already in the history of `origin/<base>` (`git log --format=%T origin/<base> | grep -x -- <tree> >/dev/null`, *without* `grep -q`: with `pipefail` an early grep exit can make `git log` fail with SIGPIPE) was applied before: no question, no guard, move it, report `already applied: <branch>`, list `applied before:` at the end. Every move into the releases folder is `LC_ALL=C mv -v --backup=numbered` (older delivery kept as `<name>.~1~`; move, never delete; English report). Since v25: nothing is deleted - after a run without error stale downloads (older copies, old versioned archives) and old apply scripts move to the releases folder too; an archive with only `blob=` lines counts as applied before when every "after" hash is the file on `origin/<base>`. Since v28: a release stopped half-way (`.git/release-state`) blocks every archive ("STOP: a release stopped in ... - no archive is applied"); `<tool> update --resume` runs `tools/release.sh --resume` and then moves the archive noted in `.git/apply-release-archive` to the releases folder; `--abandon` runs `tools/release.sh --abandon`, archive and branch stay (hint: `git switch develop && git branch -D <branch>`); the ERR trap names both. Reference: `reference/mediatools-apply-release.sh` (replace tool name, repo URL, package path).

## 11. Live update of a running process

Possible (mediatools `shrink`: `RunControl`, `SelfRestart`) - never declare it infeasible without checking this. Not `importlib.reload`; replace the whole process image with `os.execv(sys.executable, [python, -m, <pkg>, <same args>, --foreground, -y, --continue-log <file>])` at a safe point (same PID; flush stdout/stderr first). Preconditions: work units with durably stored progress; switch only between units; reinstall into the same venv path; no lazy imports on the long-running path; new release reads old state (otherwise `major`). Request/answer files `<state>/<job>.restart` + answer; `<tool> reload` writes the request; `install.sh`/`update` call `reload`. Template `templates/selfrestart.py` (set `PACKAGE`) with its tests. POSIX only; GUIs simply start the new release next time. Second reference (v28): a private download tool of the owner, 3.22.0 - a GUI restart detaches its download runs (output into a console file) and the new GUI adopts them; update plan "as soon as it fits" stops a run after its current file, installs, notes what to resume, the new GUI continues; a stall watch marks a run without progress for 10 min.

## 12. Rules for Claude in every answer

- State for every command whether it runs as normal user or with `sudo`, and why; explain options. Default: normal user (git, gh, install.sh, release.sh need no root).
- Instructions as one chain that stops at the first error, **one command per line** (each line ends with `&& \`, a guard in braces on its own line); below the block a numbered explanation of **every** command and **every** option/argument (what, why now, what it writes). Never many commands on one line - a person cannot read or take that apart.
- Command blocks (v28): first line the separator function, a box before every command, the chain ends with an abort box; say before the block what each command prints and why (also why no output is expected); language tag `bash`:

~~~bash
box() { printf '\n+%s+\n| %s\n+%s+\n' "$(printf -- '-%.0s' {1..74})" "$1" "$(printf -- '-%.0s' {1..74})"; } ; \
box "1/2 <command>: <expected output>" && \
<command> && \
box "2/2 <command>: <expected output>" && \
<command> || \
box "ABORT: a step failed - see the message above this box"
~~~

- Commands given to the user must start from the state a previous failed run may have left behind: the branch that is still checked out, files already moved, steps already done. Before `git branch -D <branch>`, always switch away from that branch first (`git switch develop`), because git refuses to delete the branch that is checked out ("cannot delete branch ... used by worktree"). When a command chain stopped half-way, the next chain first checks what already happened (guards with a message) and does not repeat steps that changed something. `git branch -D` only on the user's explicit request; before it, print the branch tip (`git rev-parse --short <branch>`) so the commits can be restored with `git branch <name> <hash>` (v28).
- Never change this skill directly; rule changes go into the next bundle version (section 0.6).
- **Wording rule (v29)**: the two ambiguous English words for the upper and the lower end never stand alone in any repository text (code, comments, docs, commit messages, tag annotations); a hyphenated form counts as bare. Use `toplevel`, start/end, first/last, upper/lower, head/tail. `tests/test_wording.py` checks the bundle. Claude's sandbox deny list contains both words, so its gates see what the owner's lists see.
- The handover PDF is built only by `docs/build-pdf.sh` from the committed `docs/dev-conventions-handover.md`, as the last step before the commit of a bundle version, never earlier and never from another text (section 0.6).
- Every guard exits non-zero AND prints why (`git status --short` is not a guard; use `test`, `git diff --quiet`, `[[ -z "$(git status --porcelain)" ]]`).
- Size limits of `find` in bytes (`-size +1048576c -size -1073741824c`), never a unit for an upper limit: GNU find rounds up to whole units, `-size -1G` matches only empty files, `-size +1M -size -1G` nothing.
- Ask for output as an attached file, never pasted back into a terminal (a pasted `a -> b` runs and truncates `b`; 110 files were emptied once).
- Never move, overwrite or delete the user's working data; try things in an own sandbox / `mktemp -d` copy first; back up before every requested change.
- A command may only use what already exists in the user's tree (check the patch is applied, by hashes, before running scripts it brings).
- Offer downloads before the instructions that use them; every file goes to `~/Downloads` or a `mktemp -d` folder.
- Deliver patches as patch archive with `patch.info`; documents with version in the file name (`name_vN_YYYY-MM-DD`).
- Before calling something infeasible, check the reference implementations (live update: section 11).
- Never commit secrets; scan deliveries for private terms.
- No unrequested changes; further findings only as proposals.
- Everything written into a repository is English (section 1b).
- Four-eyes review instructions use `tools/review.sh <base> <branch>`.
- Console output of anything Claude builds follows `templates/output-demo.sh` (section 1c).
- Name the bundle exactly (repository + tag, tarball name, artifact slug; section 0.5); after every new tag republish the artifact.
- Repository completeness (section 1a): every run-time file in the repository, samples of every local file in `examples/`, developer guide explains where each local file goes.
- Design and architecture (section 1h): before changing an existing, tested module discuss first, agree the scope, leave existing tests unchanged and name every touched module in the delivery. New code goes into a new module where possible.
- Documentation (section 1i): before a delivery run `tools/build_docs.sh` and commit what it changed; answer `docs` and `decision` in the changelog and in `patch.info`; never weaken `test_docs_current`.

## 13. Lessons learnt (why the rules exist)

Privacy gate passed without deny list in Claude's sandbox; real name and private address in a public history (identities unchecked); tests changed the real desktop; unbounded `waitpid` hung a gate run; pasted output emptied 110 files; one-line command chains unreadable; repository completeness (session-snap 2.1: icon existed only as a string in code and in `~/.local`, no samples of the privacy lists); each tree checked in full once (five full gate runs for two trees in one release); gates before any merge (half merge on `develop`); one `&&` chain (install ran after failed release); guards must fail loudly; use only what is in the tree; verify patch applied before running its scripts; exclusion lists only grow, guarded by tests; check references before claiming infeasible; `check.sh` activates venv (push failed with missing pycodestyle); shellcheck is a gate, not a memory item; nothing loose in `~`; Claude puts the release part into `patch.info`; fixed pauses after every push and no measurement made GitHub's queue look guilty (measured: queue 0-4 s, gate jobs about 2 min) - poll for registration and time every step; `git difftool --dir-diff` showed anonymous temp folders and symlinks into the working tree - `tools/review.sh` with named real copies; German dialogs in the bundle and German output added in v9 although every project is English - rule 1b; `gh pr create` failed with a passing GitHub error and the script went on with an empty PR number (die lost in `$(...)`) - retry create and merge, stop without a number; the CI template of v15/v16 gated every push to `main`/`develop` and every tag (twice the runs, two more minutes at the tag) although the aim was only finer messages - v17 gates each tree once; v17 carried `__pycache__/*.pyc` from Claude's test run (`git add -A`, no `.gitignore`) - run tests with `PYTHONDONTWRITEBYTECODE=1 -p no:cacheprovider`, list the files of a commit before delivering, review before the tag; the first real run of the polling GitHub `release.sh` waited 600 s silently - gh 2.45 (Ubuntu 24.04) has no `gh pr checks --json`, the error went to /dev/null and the fake `gh` accepted `--json` - v19 reads the plain output, shows every answer of gh and the progress of each CI job; release tests failed in CI because `FORCE_COLOR=1` leaked into them - they set `NO_COLOR=1`, and every bundle test runs once with `FORCE_COLOR=1 CI=true` before a delivery; session-snap 2.1.4: `merge/vX.Y.Z` was the tagged commit (develop held nothing new), the finished tag run on it counted as the checks of the pull request and the merge was refused five times - v20 counts only required checks (`gh pr checks --required`); session-snap 2.2.0 took 17 min, 9 of them three CI runs on two contents (GitHub's merge commits forced a merge-back PR; release tree gated again locally) - v21 builds locally, one CI run on exactly the published commit, direct push; the copied bundle tests took half the test time of a small project - v21 manifest skips them while unchanged; colours missing in `mediatools update` because its log `tee` makes stdout a pipe - `FORCE_COLOR=1` for a real terminal, codes stripped for the log; questions waited unnoticed - bell + desktop notice; session-snap 2.2.1: gates showed 1186 s, ran 61 s - the check.sh question waited inside the gates - v22 answers in advance, free workers without a question, waiting listed apart (net tool time); a transient failure forced a full new run and a new CI run (new release commit) - v23 gate cache per tree and `--resume` with the same commit; a project test with a fixed list of bundle files broke on `answers.sh` - take the list from `tools/bundle.sha256`; `cp -n` warns on coreutils 9.4 - `--update=none`; filetag 0.3.1 `analyze` printed only `... sending file` without saying which file, and "the video duration cannot be read" hid "moov atom not found" - v24 work in units, cause from the helper; an archive applied by hand stopped the next update ("develop differs from the base") - v24 applied before; an older delivery in the releases folder could be overwritten - `mv --backup=numbered`; "Require linear history" on and merge commits off blocked the v23 release of filetag twice - v24 settings list; five `find` runs found none of tens of thousands of videos (`-size +1M -size -1G`) - sizes in bytes; the public bundle's privacy gate read only list files and missed the folder names a tool derives as terms - v27 term sources; the bundle ran its tests serially and twice per push and had no Python gates - v27 the bundle applies section 4 to itself; two rules (keyring, upstream tools) stood for weeks only in the account skill, in no tag - v28 sync rule and `tests/test_versions.py`; a chain could not delete the branch of a discarded patch (still checked out after a stopped release) and stopped after an `mv` had run - v28 commands start from the state a stopped run left; the CI progress never reached 100 % (last steps between two queries) - v28 last line of a finished job; `update` took a new archive while a release had stopped - v28 `--resume`/`--abandon`; the handover PDF was delivered several times built from an older Markdown - v29 PDF in the repository, test against the Markdown's SHA-256; the bundle gate stopped on a bare ambiguous word in a commit message (Claude's sandbox list lacked the word) - v29 wording rule and test; fork of pivot (v30): `git push` asked for a password (HTTPS remote written by Claude), the first privacy run had 21 findings in upstream files and other tools' lists, the security gate failed on upstream's own advisories, `cargo audit`'s exit 1 with `pipefail` hid the report, `set -e` does not act inside `run_gate || code=$?`, the pre-push hook inherited `GIT_DIR` of the pushing worktree, a `.pyc` was committed again, the gates were built after v28 while v29 existed - chapter 14; the conventions said how a change is released, not how the code is cut, and nothing kept a later change from breaking a tested module - v32 chapter 15; four releases of session-snap without a change below `docs/`, a module, a key and a decision documented nowhere - v33 chapter 16; a test read a real browser profile, unseen in Claude's sandbox - v33 `HOME` isolated; the fork's security gate failed with a JSON error: `cargo audit` wrote TLS warnings about an unreadable CA certificate into its JSON report - chapter 14 note on CA certificates, v34 `json_report`; `own_gates.py` passed although mypy had stopped at a broken configuration file - v34 a checker that could not check fails the gate; the tray icon of a tool was missing after a reboot because its autostart entry lay in the still locked home folder - v35 section 1j.

## 14. Migrating an existing project (Appendix C)

1 tree hash/source to Claude; 2 version into `__init__.py`, remove `VERSION`; 3 XDG paths + one-time move; 4 `install.sh` (venv path, link, tag argument, remove old); 5 privacy lists to `~/.config/<tool>/privacy/`; 6 `tools/release.sh` (platform variant!) + `tools/same-code.sh` + tests; 7 CHANGELOG `[Unreleased]`, CONTRIBUTING release section; 8 commit on `feature/conventions`, `tools/release.sh`, answer `y`, part `minor`; 9 `same-code.sh main develop vX.Y.Z` and `~/.local/bin/<tool> --version`; 10 old venv only removed when no process runs from it, rewrite generated files (menu, systemd units); 11 `<tool> update`; 12 live update if units with stored progress; 13 deliver the conventions step once more in the installed `update` format; 14 `check.sh` gate `shell`, venv block, `.venv/` in `.gitignore`; 15 GitHub: `tools/github/release.sh` as `tools/release.sh`, optional `tools/after-install.sh`; 16 repository completeness (section 1a); 17 check cache from `templates/check-cache.sh` in `check.sh`; 18 privacy scan fails without terms and checks identities; 19 no-reply git identity (clone + global); 20 tests isolated, bounded waits; 21 recreated repository: tags in groups of at most three; 22 GitHub projects: `tools/release.sh` and its tests from bundle v9 (polling, time measurement), no fixed `RELEASE_WAIT` in own instructions; 23 everything in English: `release.sh`, `same-code.sh` and tests from bundle v10, translate the project's own German; 24 `tools/review.sh` + `tests/test_review.py` from bundle v10; 25 line length 120 for pycodestyle (`check.sh`) and pylint (`pyproject.toml`); 26 GitHub: `tools/release.sh` + tests from bundle v12 (retries, bounded test waits), `templates/check-cache.sh` block 1 from v12; 27 console output like `templates/output-demo.sh` (section 1c); 28 `templates/output.sh` as `tools/output.sh`, sourced by the scripts; 29 bundle v15: `tools/check.sh` from `templates/check.sh` (keep own gate commands and check cache), `tools/pytest_progress.py` via `tests/conftest.py`, GitHub `.github/workflows/ci.yml` from `templates/ci.yml`, `tools/release.sh` + tests from v15; 30 bundle v16: `tools/output.sh`, `tools/release.sh`, `tools/same-code.sh`, `tools/review.sh` + tests from v16; 31 bundle v17, GitHub: CI steps one per gate from `templates/ci.yml`, triggers of v17 (pull requests only, tag = release check, no branch-push runs); a project with its own workflow keeps file and workflow name, never adds triggers; 32 bundle v19: GitHub `tools/release.sh` + `tests/test_release_tools.py` from v19 (gh 2.45, visible wait, job progress, `NO_COLOR=1`), Forgejo `tests/test_release_tools.py` from v19; 33 bundle v20: GitHub `tools/release.sh` + tests from v20 (required checks only); 34 bundle v21: byte-identical copies of `tools/output.sh`, `tools/pytest_progress.py`, `tools/bundle_tests.py`, `tools/same-code.sh`, `tools/review.sh`, `tools/release.sh` (platform), `tests/test_release_tools.py` (platform), `tests/test_review.py`; `tools/bundle.sha256` from `manifests/<platform>.sha256`; conftest loads `bundle_tests`; `pytest-xdist` dev dependency; `check.sh` workers block from `templates/check.sh`; fixed waits in tests replaced; verify `sha256sum -c tools/bundle.sha256`; 35 bundle v21, GitHub by hand: settings of section 7; 37 bundle v23: `tools/release.sh` + tests byte for byte, `tools/bundle.sha256`, check cache per gate in `check.sh`, project tests that copy bundle files take the `tools/` entries of `tools/bundle.sha256`, `<tool> update` passes `--resume`/`--abandon`; 36 bundle v22: `tools/answers.sh` new, `tools/release.sh`, `tools/pytest_progress.py`, `tests/test_release_tools.py` byte for byte, `tools/bundle.sha256` from the manifest, `check.sh` workers block + sourcing `tools/answers.sh`; optionally `~/.config/dev-conventions/release.conf` from the sample; 38 bundle v24: loops over units like `templates/output-demo.sh --units`, `<tool> update` with applied-before and `mv --backup=numbered` (`reference/mediatools-apply-release.sh`), CONTRIBUTING: one owner per feature branch, rebase, `--force-with-lease` only on the own branch, `pull --ff-only` on `main`/`develop`; GitHub by hand: linear history off, merge commits only, branches up to date on; no byte-copied bundle file changed, `tools/bundle.sha256` stays; 40 bundle v26: README section `## How this project is built` (badge, Mermaid, `docs/images/check.tape` recording, link to the public bundle), `.tape` as text source in the project's privacy scan; `tools/bundle.sha256` stays; 41 bundle v27: once per user `~/.config/dev-conventions/privacy/sources.txt` from `examples/privacy/sources.sample.txt` (`chmod 600`); a tool whose privacy lists are not in `~/.config/<tool>/privacy/` moves them there at its next release (item 5); `tools/bundle.sha256` stays; 42 bundle v28: `install.sh` from `templates/install.sh` (only the project block edited; private hosts into `~/.config/<tool>/install.conf`; former own installer replaced; check the part after the block against `manifests/install-body.sha256`), `<tool> update` step 1 via `~/.local/share/<tool>/install.sh --latest`, both `release.sh` variants and `tests/test_release_tools.py` byte for byte, `tools/bundle.sha256` from the new manifest, `--resume`/`--abandon` in `<tool> update` (reference script), keyring (section 1e) and upstream tools (section 1f) if not done yet; 43 bundle v29: the project's privacy scan also reads the shared `~/.config/dev-conventions/privacy/` lists (union with its own), `tools/answers.sh`, both `release.sh` variants and `tests/test_release_tools.py` byte for byte, `tools/bundle.sha256` from the new manifest, wording rule, optionally signing (git settings, "Signing Key" on GitHub, same key in `ALLOWED_SIGNERS`); 44 bundle v31, forks: `check.sh`, `privacy_scan.py` and new `own_gates.py` of the gates branch from `templates/fork/`, project block carried over, `UPSTREAM_CHECKS` set, `.venv/` in its `.gitignore`; 39 bundle v25: `<tool> update` deletes nothing (stale downloads and old apply scripts move to the releases folder after a run without error), applied before also by blob hashes, `LC_ALL=C mv -v --backup=numbered`; `tools/bundle.sha256` stays; 45 bundle v32: the design rules of section 1h apply to every new module and every change from now on (existing code is not rebuilt), the first load-bearing decision starts `docs/decisions/` with record `0001`, no design limit of pylint raised; `tools/bundle.sha256` stays; 46 bundle v33: the documentation check of section 1i (copy the files, fill in `tools/docs_project.py`, generators return their text, `tools/build_docs.sh --all` once, close every finding, never exempt it; mediatools replaces its own files of 1.32.3), tests isolate `HOME`; `tools/bundle.sha256` stays; 47 bundle v34: forks take `check.sh` and `own_gates.py` from `templates/fork/` again (project block carried over), a project gate that reads a tool's output follows the rule of section 4, own CA certificates readable for everyone; `tools/bundle.sha256` stays; 48 bundle v35, only a tool that starts at login: entry from `templates/autostart.desktop` in `/etc/xdg/autostart`, old entry out of `~/.config/autostart`, check after the next login (section 1j); `tools/bundle.sha256` stays.

Not in the bundle, adapted per project: `tools/check.sh`, `tools/privacy_scan.py`, `.githooks/pre-push`. Since v28 `install.sh` is a bundle template (section 5; only its project block is adapted).

Project-specific notes stay in the respective project, not in this skill and not in the public bundle (since v26 the former Appendices D and E live in their project).
