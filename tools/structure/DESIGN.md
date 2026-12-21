# Repo add-ons design

This folder sets up a checkout of the repo and checks it on commit. The `structure` command that
checks guidance and generates its links is the `tools/agent-structure` submodule, whose contract is
`tools/agent-structure/DESIGN.md`.

| Part | What it does |
|---|---|
| `bin/repo-install` | Sets up a checkout. See [Setup](#setup). |
| `git-hooks/` | Checks commits and keeps generated files current. See [Git hooks](#git-hooks). |
| `bin/repo-checks` | Checks the working tree. See [Repo checks](#repo-checks). |
| `bin/ty-script` | Type-checks single-file scripts. See [ty-script](#ty-script). |

All of them need the submodules: `git submodule update --init`.

## Setup

`tools/structure/bin/repo-install` runs from anywhere, finds the repo from its own location and
honours HOME. Running it again on a current setup changes nothing.

1. Run `structure sync`.
2. Install the LaunchAgents and Git hooks:

| What | Where it goes |
|---|---|
| `tools/*/launchd/<label>.plist` | filled in and copied to `~/Library/LaunchAgents/<label>.plist` |
| `tools/structure/git-hooks/` | this checkout's `core.hooksPath`, if unset |

- `--no-launchd` leaves launchd alone, for trying setup against a temporary HOME.
- Commands are linked into `.agents/bin`. Put it on PATH for interactive shells, for example with
  direnv.
- Skills and MCP servers are set up inside the checkout only. Setup writes nothing to the home
  folder besides LaunchAgents.
- Tools that are submodules keep their own independent installers.

### LaunchAgents

- The plist is copied because macOS can refuse a symlink. Its HOME, REPO, DIR, UV and PATH
  placeholders are filled in, and PATH includes the checkout's `.agents/bin`.
- A job is loaded or reloaded when its installed file differs or it is not loaded.
- Installed LaunchAgents stay, even if their template is removed. A tool's own `uninstall` removes
  its LaunchAgents.

**Installing from inside a job.** Reloading a job kills its descendants, which can include the
install itself, such as in a session started from the phone through agent-server. `repo-install`
guards against this; the tools' own `install` does not.

- It gets the job's PID from `launchctl print` and checks whether that is an ancestor of the install.
- By default it leaves that job's plist unchanged, does the rest, then exits nonzero with an error
  that names the job and asks for `--force`.
- With `--force` it writes the plist and hands `bootout` and `bootstrap` to a detached process in its
  own session. That process waits about 2 s so the install can finish, and logs to a file in
  `$TMPDIR` whose path the install prints. The session running the install ends when the job reloads.

## Git hooks

| Hook | What it does |
|---|---|
| pre-commit | Runs `repo-checks --hook --stdin` on the staged paths. A failure stops the commit. |
| post-checkout, post-merge, post-rewrite | Run `structure sync`. A failure prints the errors and the retry command, but the Git operation still succeeds. |

Use these hooks rather than `structure install-hook`: pre-commit includes `structure hook`.

## Repo checks

`repo-checks` checks the working tree. Checks are functions in `scripts/repo_checks.py`.

| Mode | Checks |
|---|---|
| Always | Guidance: `structure check`, or `structure hook` in pre-commit |
| Always | Paths everywhere outside individual projects, including the root, `realms/` and `tools/` |
| On-change | Paths in each touched project, including links and sources that point outside it |
| On-change | `make lint` in each touched tool that has code |

- With no arguments, every folder counts as touched.
- Pre-commit runs `repo-checks --hook --stdin` with NUL-separated, repo-relative staged paths. A
  staged rename supplies both paths.
- Staged paths only select which on-change checks run. Path and lint checks read the working tree;
  guidance checks also validate the staged files.

**Submodules.** Path and lint checks cover only the files `git ls-files` lists in this repo, so
submodule contents are neither path-checked nor linted here; each submodule checks its own. Links
from this repo into a submodule are still checked. Guidance checks cover whatever `structure.toml`
includes. A missing `tools/agent-structure` or `tools/md-viewer` stops the run with the command
that fetches it.

**Path checks** use md-viewer's rules for relative Markdown links and headings.

- They reject links into `tmp/` and links into an `archive/` from outside its owning folder.
- Local paths under `[tool.uv.sources]` in a `pyproject.toml` or PEP 723 script must point to
  directories.
- A link to a file listed in the `files.toml` of an enclosing folder passes even when the file is
  not pulled.
- The root `md-viewer.toml` supplies the ignore list.

**Lint checks** run `make lint` in the tool's folder.

- A tool has code if it has non-Markdown files outside `skills/`, `mcp/` and `launchd/`.
- A missing `lint` target or a nonzero exit fails the check.
- A touched tool folder that no longer exists is skipped.
- `UV_LOCKED` stays unset, so script tools can build their environments without lockfiles.

## ty-script

`ty-script FILE...` type-checks PEP 723 scripts, each in the environment its header declares.

- A file without a script header, or whose environment cannot be built, fails.
- Every file is checked, and any failure makes the exit nonzero.
- `TY` overrides the `ty` command, for example `TY="uvx ty@1.5.0"`.
