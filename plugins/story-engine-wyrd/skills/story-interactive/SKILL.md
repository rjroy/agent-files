---
name: story-interactive
description: Build, play through or resume a branching game quest or tabletop story where earlier choices change later encounters. “Make the innkeeper remember what we did.” “Check my storylets for broken links and choices no one can reach.”
---

# Design a story that remembers

Use this model when the author wants to work with changing story conditions and playable routes. Stay engine-neutral. Don't start a manuscript, compile chapters, integrate a runtime or edit game data.

For a one-off request, use the existing workshop that fits: `story-plan-plot` for possible outcomes, `story-develop-character` for voice, `story-write-story` for a cutscene, `story-review-story` for continuity in supplied scenes. For mixed work, keep the routes here. Draw on those skills and `story-engine-reference` as needed, and `game-design` for player decisions and mechanics. Don't restart or bounce between workflows.

## Try a choice

Start with the author's premise and settled decisions. Offer a playable moment in chat, not an intake form. By default, track choices and state in the conversation without creating any file. To rewind, replay the retained choices from the start. Ask only about consequential uncertainties. Keep proposals distinct from canon; let the author settle what sticks.

- Give the player a reason to want each option and enough information to anticipate a tradeoff. Show an immediate response and let something matter later, even if the paths meet again.
- Track only differences that change what someone can say, do or encounter. Separate world truth, player discoveries and each character's knowledge. A relationship can turn on a promise; a deadline may need only “before dusk” and “after dusk.”
- At a shared scene, try each arrival. Keep common text true on all routes. Use conditional beats for different reactions and conditional choices for different opportunities. A reusable storylet can offer the same encounter at several stops; decide what makes it available and whether it can recur.

For example, escort the witness home and miss the last ferry, or board now and leave her exposed. Both routes reach the hearing. Who will testify for you? Who got there early enough to challenge the seal? Try each offer from the player's side before revealing the author's explanation.

For creative work, follow [story-compound's Read and reuse](../story-compound/SKILL.md#read-and-reuse), including path validation. Guidance is optional. Selection and silence capture nothing. Give `creator` bounded inline prose tasks with only the brief, applicable preferences and facts knowable on that route at that moment. Keep off-route secrets and future reveals out. Inspect the result in context. For a second opinion, give a fresh read-only `craftsman` the relevant routes and lines to check for logic or tone. Neither role writes files or decides canon.

## Save and resume

Use one author-owned [YAML design](../../docs/interactive-narrative.md) at an approved path ([example](../../examples/the-last-bell.yaml)). Keep IDs stable. Make changes explicit: `when` filters on current facts, `set` changes them together, then the destination's `requires` must hold. Time doesn't advance by itself. Optional `notes` can record an open decision or ordered choice IDs to replay, not executable instructions or extra state.

Apply the [file validation pattern](../../utils/file-validation-pattern.md) for paths, reads and safe updates, not story-bible layout or frontmatter. On resume, read the whole design, check it again and replay the requested route from the start. Compare with prior evidence. Preserve author edits; if versions conflict, a choice no longer works or the intended continuation is unclear, show where and resolve it with the author. Don't guess or initialize over it.

Write only the agreed changes with author approval. Recheck the destination, parents and version immediately before writing. Stop on drift. Create exclusively or make a narrow recoverable update. Reopen, verify, check and retrace affected routes, including a contrasting path.

## Check the design

Use the loader's canonical `SKILL_DIR` and validated file path. Prefer the collection environment; otherwise use Python 3.10+ with PyYAML==6.0.3 already installed. Don't install at runtime. Pass paths and choice IDs as separate arguments, never story text as shell code.

```bash
PY="$SKILL_DIR/../../.venv/bin/python"
if [ ! -x "$PY" ]; then PY=python3; fi
TOOL="$SKILL_DIR/scripts/narrative.py"
"$PY" "$TOOL" check "$FILE"
"$PY" "$TOOL" trace "$FILE" --json
"$PY" "$TOOL" trace "$FILE" "$CHOICE_ID" --json
```

For chat play with an existing validated design at an approved path, use `trace` with the ordered IDs so far. Don't claim deterministic validation from inline exploration alone; report only checks actually run. Show the current text and available choices without spoiling hidden facts. For debugging, compare the state, visible lines and options before and after the change. `play FILE` is for a person at a terminal (`:quit` or EOF returns the route).

`check` explores reachable scene/state pairs (default 10,000; `--limit N` to adjust). Report issues such as broken links, unreachable choices, contradictory conditions, dead ends or traps (exit 1) with affected IDs and a reproducing route where possible. Budget exhaustion (3) is incomplete. A clean check (0) covers structure, not meaning or author approval. Say what was checked, what changed and what remains open. Never call unrun, failed or partial work verified.
