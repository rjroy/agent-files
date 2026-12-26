---
title: Codex setup
date: 2026-12-25
status: complete
source: scripts/README.md
tags: [codex, setup, skills]
---

# Codex setup

- [x] Add the Codex setup script, usage guide and isolated tests.
- [x] Verify discovery, preview, apply, repeat runs and conflict handling.
- [x] Complete independent review.

## Decisions

The request was to add a Codex counterpart to the existing setup scripts.
Follow Freehand's preview and explicit apply workflow. Keep generated links
in the Codex profile so a checkout at `~/.agents` stays clean. Codex already
discovers skills in `~/.agents/skills`. Keep the shared `AGENTS.md` as the
source of global instructions.

## Verification

In a disposable profile, Codex CLI 0.180.0 returned user skills from both
`$CODEX_HOME/skills` and `$HOME/.agents/skills` through `skills/list`.
It reported one entry for a skill linked from both locations.

The checkout smoke test created 85 skill links and the global instructions
link. A second apply made no changes. Codex loaded 84 skills and rejected
`music-engine-reference` for missing YAML frontmatter, tracked in Waystation
as `af-c06`. The live profile was only previewed.

Review identified a redirected skills directory that could write into a
nested skill root. Setup now checks the resolved destination before writing.
All 14 Python tests in `scripts/tests` passed, including the new regression
case. Independent review found no further issues.
