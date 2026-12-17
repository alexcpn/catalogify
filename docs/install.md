# Installing and running catalogify

## Quickstart: Agent skill

Install the package from PyPI, then copy its skill into your agent:

```bash
uv tool install catalogify
catalogify install
```

`uv tool install catalogify` uses the published PyPI version. **To test changes
on `main` before a release**, install from GitHub instead:

```bash
uv tool install --force git+https://github.com/alexcpn/catalogify
catalogify install
```

The second command matters: your agent reads a copied skill, so upgrading the
package alone does not update its instructions. Restart the agent after either
installation. Python 3.9+ and `bash` are required; git adds history mining and
incremental updates but is optional. See [Requirements](#requirements).

Open the repository you want to document and **enter these in the agent chat**:

```text
Use catalogify to generate a knowledge catalog for this repo.
Use catalogify to clarify the open questions in knowledge/.
Use catalogify to validate knowledge/ and verify its claims against the repo.
```

Run the prompts in order. The first creates `knowledge/`; the second asks you
about facts the agent could not establish. Your answers become part of the
catalog and survive later updates. You can skip a question and leave it open.
After committing code changes, ask your agent to check and refresh the catalog:

```text
Use catalogify to update knowledge/ from its last recorded commit, then validate and verify it.
```

The skill handles the supporting terminal commands. Run this before using the
catalog to plan another change; freshness checks happen when you invoke the
workflow.

**Tell it what the code doesn't say.** Before the first run, or at any point
later, put a `GUIDANCE.md` in `knowledge/`. The agent reads it on every run and
never edits it. It helps most with things no scan can find, such as a pipeline
whose stages never import each other and only meet through a queue or a table.
Name the stages in order and ask for one Pipeline concept that walks them. If
you add or change the file after the catalog exists, the next update checks
every concept against it and fills in what's missing. More in
[Steering a bundle](configuration.md#steering-a-bundle).

For deeper explanations, add `detail: detailed` to the generate or update
prompt. This changes the depth of each concept without adding more concepts:

```text
Use catalogify to generate a knowledge catalog for this repo. Use detail: detailed.
```

[![asciicast](https://asciinema.org/a/xSfPT9wUxCD78mz0.svg)](https://asciinema.org/a/xSfPT9wUxCD78mz0)
## Cursor plugin

This repository is also a Cursor plugin marketplace. The plugin lives in
[`plugins/catalogify`](../plugins/catalogify) and carries the same skill that
`catalogify install` copies. It does not install the CLI. When `catalogify` is
not on `PATH`, or its version differs from the skill's, the skill runs the
commands as `uvx catalogify@<version> …` instead, so you need either
[uv](https://docs.astral.sh/uv/) or a matching `uv tool install catalogify`.

To try it before it is listed, link it into Cursor's local plugin directory
and reload Cursor:

```bash
git clone https://github.com/alexcpn/catalogify
ln -s "$PWD/catalogify/plugins/catalogify" ~/.cursor/plugins/local/catalogify
```

`plugins/catalogify` is generated. Edit the skill sources and run
`python3 integrations/cursor/build.py`; CI fails if the two drift apart.
## Spec Kit extension

Also available as a Speckit Extension https://speckit-community.github.io/extensions/okf

```bash
specify extension add okf --from \
  https://github.com/alexcpn/catalogify/releases/download/v0.10.1/speckit-okf-0.10.1.zip
```

Then **enter these in your agent chat** (use the command names your agent
registered):

```text
/speckit.okf.generate
/speckit.okf.clarify
/speckit.okf.validate
/speckit.okf.verify
```

After code changes, use `/speckit.okf.update`. Add `detail: detailed` to
`generate` or `update` arguments when you want deeper explanations for that
run, for example `/speckit.okf.generate detail: detailed`.

| Spec Kit command | Purpose |
| --- | --- |
| `/speckit.okf.generate` | Create a catalog from code and git history. |
| `/speckit.okf.update` | Refresh concepts affected by code changes. |
| `/speckit.okf.clarify` | Ask you to resolve open questions. |
| `/speckit.okf.validate` | Check the bundle's OKF structure. |
| `/speckit.okf.verify` | Check claims against the repository. |

**Command names depend on your agent.** Spec Kit names them after the
integration you chose. Claude Code and Codex register them as skills with
hyphens (`/speckit-okf-generate`, `/speckit-okf-verify`, …); other agents get
the dotted form shown here. Install the extension *after* choosing your agent
integration. Adding an integration later does not register extensions that
are already installed, so rerun the install with `--force`.

The extension reads its config from `.specify/extensions/okf/okf-config.yml`.
See the [extension guide](../integrations/speckit/README.md) for more installation
details
## Upgrade

**Upgrading is two steps.**
`catalogify install` *copies* the skill into each agent's skills directory. Those
copies do not track the package, so a new version of the CLI leaves your agents
following the old instructions.

```bash
uv tool upgrade catalogify     # 1. the CLI
catalogify install             # 2. the skill copies (overwrites by default)
```

Check that both actually moved — they are versioned independently:

```bash
catalogify --version                                  # the CLI
grep -m1 version: ~/.claude/skills/catalogify/SKILL.md # the skill your agent reads
```

Then restart your agent so it reloads the skill.

### Installing an unreleased version

`uv tool install catalogify` and `uv tool upgrade catalogify` use PyPI, so they
do not include changes merged after the last release. To run `main` or a local
checkout, force a reinstall over the existing one:

```bash
uv tool install --force git+https://github.com/alexcpn/catalogify   # from main
uv tool install --force /path/to/catalogify                         # from a checkout
catalogify install                                                  # then the skill, as always
```

`catalogify install` already forces overwrites, so it needs no flag of its own.
`--force` there exists only for `--scope project`, which refuses to clobber an
existing project-local skill without it.
Installing from GitHub does not change the declared package version, so
`catalogify --version` can still show the same number as the PyPI release.

By default, `catalogify install` copies the skill into every agent's user-global
skills directory (`~/.claude/skills`, `~/.cursor/skills`, `~/.codex/skills`,
`~/.agents/skills`). Use `--agents claude,cursor` to target specific agents.
The bundled `install.sh` / `install.ps1` do both installation steps, install
`uv` if needed, and fall back to `pip install --user`.
## Requirements

- **Python 3.9+**
- **`bash`** — present on Linux and macOS; on Windows the wrapper finds the `bash.exe` that ships with [Git for Windows](https://git-scm.com/download/win), starting from where `git.exe` is installed. It never uses the `bash.exe` in `System32`, which is a WSL launcher.
- **`git`** — needed for history mining, repository verification and incremental updates. Initial generation and structural validation work without it; see [What it runs on](examples.md#what-it-runs-on).
## Uninstall

```bash
catalogify install --uninstall    # remove from every agent's skills dir
uv tool uninstall catalogify
```

Run `catalogify install --list` first to see where it is installed.
