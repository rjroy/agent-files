# Repository setup scripts

## Codex setup

Run from the checkout with Python 3 and symlink support.

```sh
./scripts/setup-codex.py          # preview without writing
./scripts/setup-codex.py --apply  # create missing links
```

Setup links the shared `AGENTS.md` and individual skill directories into the
Codex profile at `~/.codex/AGENTS.md` and `~/.codex/skills/`. Set `CODEX_HOME` to
select another profile or use `--home PATH` to override it for this command.
Codex CLI 0.180.0 was verified to read both the profile skills directory and
[`~/.agents/skills`](https://developers.openai.com/codex/skills/). Setup skips
skills already visible at the latter path with the same name and source.
This keeps generated links out of a checkout at `~/.agents`.

Setup looks for child directories containing `SKILL.md` under `.agents/skills`,
`skills`, then `plugins/*/skills` in plugin name order. For matching directory
names, the last source wins. Setup leaves correct links alone and stops before
writing if a managed path holds a conflicting file, directory or link, or if
the profile skills directory resolves into the checkout. It leaves
`config.toml` and installed plugins alone. Rerun after adding skills and start
a new Codex session to pick up changes.

Run the offline tests with `python3 scripts/tests/test_setup_codex.py`.

## OpenCode and Slim setup

Requires Node.js 18 or later. From the repository root, inspect the default
preview first:

```sh
node scripts/setup-opencode.mjs
```

Preview performs no writes. Apply only after reviewing its plan:

```sh
node scripts/setup-opencode.mjs --apply
```

Setup uses `opencode.json` or `opencode.jsonc` in `$XDG_CONFIG_HOME/opencode/`
(or `~/.config/opencode/` with no override). On native Windows, `~` is
`$env:USERPROFILE` and setup can create `opencode.json` for a fresh installation.
On Linux, an existing config is required. Setup refuses malformed, symlinked,
or ambiguous configs. Strict JSON is supported in either file; JSONC with
comments or trailing commas is refused without modification.

When needed, setup adds existing repository skill roots—`.agents/skills`,
`skills`, and plugin `skills` directories that contain a `SKILL.md`—to the
existing `skills.paths` array or `skills` array, preserving that config shape
and unrelated settings. A changed config is atomically replaced with a
recoverable backup beside the original. No-op applies preserve its bytes and
create no backup.

On Linux, setup manages three symlinks under the OpenCode config directory:

<<<<<<< Updated upstream
- `AGENTS.md` to this repository's `AGENTS.md`;
- `oh-my-opencode-slim/` to `omo-slim-agents/`.
=======
- `AGENTS.md` to this repository's `COMMON.md`;
- `oh-my-opencode-slim/` to `omo-slim-agents/`;
- `oh-my-opencode-slim.json` to `config/oh-my-opencode-slim.json`.
>>>>>>> Stashed changes

On native Windows, setup registers `COMMON.md` under `instructions`, adds
`oh-my-opencode-slim` to the OpenCode V2 plugin configuration if absent, and
uses a directory junction for `oh-my-opencode-slim/`. Slim expects its JSON at a
fixed filename, so setup installs a copy to avoid requiring file symlink
privileges. After pulling or editing roster changes, preview the refresh with
`node scripts/setup-opencode.mjs --refresh-slim`, then add `--apply` to update
the copy and save a backup. Refresh replaces the entire installed Slim JSON.

If chezmoi manages a config that setup changes, reconcile the chezmoi source
before its next apply. Use `/reload` if OpenCode has not picked up the changes.

Correct existing links are left alone. A conflicting file, directory, or
different/dangling link at a managed path stops setup before writes. For a
repository relocation, inspect the old link target and remove only a confirmed
link to the former checkout. Update any old `skills` or `instructions` paths in
the OpenCode config, then preview and apply from the new checkout.

Run the isolated setup contract suite with:

```sh
node --test scripts/tests/setup-opencode.test.mjs
```


## Freehand setup

Freehand discovers personal skills only from `~/.freehand/skills` (or `$FREEHAND_HOME/skills`),
so this script links each skill directory found in this repository — `.agents/skills`,
`skills`, and every `plugins/*/skills` that contains a `SKILL.md` — into that directory,
one link per skill name, letting a later root replace an earlier one of the same name.

```sh
./scripts/setup-freehand.py            # preview; performs no writes
./scripts/setup-freehand.py --apply   # create the missing links
```

Idempotent: rerunning only adds missing links, refuses conflicting or non-symlink paths,
and leaves correct links untouched. Run it again after adding a skill to a plugin.

It also links `AGENTS.md` as `~/.freehand/AGENTS.md`, the global instructions Freehand
injects into every session — the same shared guidance OpenCode gets via its own
`AGENTS.md` link.

Tests: `python3 scripts/tests/test_setup_freehand.py` (offline).
