---
name: story-review-story
description: Check continuity, spot contradictions or trace who knows what across story chapters or branching game quest routes. Also offers a separate first-time reader reaction on request. Read-only and informational.
---

# Review a story on demand

## Standalone game narrative check

For a Wyrd interactive YAML design or a deterministic graph check, use `story-interactive` read-only validation or trace to check authored transitions. If the design is missing, ask for it and wait. Stop after the graph check unless dialogue or lore also needs review; handle that separately below without routing back.

For continuity questions about quest branches, game dialogue or scenes, stay on this path even if no excerpts are supplied. Use available sources. If needed, ask for the relevant game excerpts or file paths and any missing route conditions, then wait here. Never fall through to the manuscript procedure.

Give a fresh read-only `craftsman` the user's question and the exact excerpts, nodes or file paths to compare. Limit the comparison to those sources and supplied route conditions. No story directory, state creation or edits.

Ask the reviewer to trace each reachable route separately. Mutually exclusive outcomes can differ. Where branches rejoin, check what the player and each NPC could know on each incoming route. Cite the choices, conditions and lines or node IDs that conflict on the same route and explain the consequence. Flag missing triggers or offscreen information as unknown, not proof of a contradiction. Return the findings and coverage limits as informational only, never a formal gate. Stop here.

## Manuscript review

Start with the story directory and the user's question. Ask only if the story or the requested scope is unclear. Default to continuity across all completed chapters, even those covered by earlier checkpoints. This review never blocks generation, satisfies an automatic check, changes files or records acceptance.

## Identify the manuscript

Resolve the supplied directory and keep story reads inside it. For a canonical `.story-state/<Story>/` bible, check `PLAN.md`, `metadata.json` and chapter status together. A completion counter alone doesn't establish which chapters are complete.

Recognize flat `chapter-N.md` files and numbered `part-P/chapter-N.md` folders at the manuscript root or under `chapters/`. Compare numbers numerically regardless of padding; check `chapter_number` where present. Don't merge competing layouts. Exclude samples, partial drafts and compiled copies.

Follow [Reading older stories](../../docs/story-bible-schema.md#reading-older-stories) when local numbering restarts in each part. Verify the supplied paths and each `(part, local chapter)` → global number against the plan and records. If present, `metadata.legacy_chapter_numbers` maps story-relative part file paths to global integers; unmapped paths are already global. Without that map, accept an unambiguous sequence established by the plan and records. Ask about conflicts or ambiguous order before dispatch. Never rename files or write a mapping. Review coverage never restarts at a part boundary.

Name missing files, gaps, duplicates or conflicting state. Don't guess between versions, silently shorten the requested range or repair the story. If nothing is complete, say so. If the scope can't be established, explain what's needed before review.

## Dispatch

Use a fresh `craftsman` for each review, including verification after changes. The receiver loads `agent-procedures` and its canonical `SKILL_BASE/references/index.md`, validates the ID and read-only review role, then loads the indexed procedure. Never dispatch to the procedure ID itself.

```yaml
procedure: story-engine-wyrd-story-reviewer
scope: Read-only on-demand continuity review of the specified completed chapters and relevant canon.
request: Check continuity, including the user's specific concern. Return informational findings only.
mode: continuity
inputs:
  story_directory: <resolved story directory>
  chapter_range: <inclusive global range>
  chapters: <global chapter numbers paired with actual paths in reading order>
```

Include the actual question and, for verification, the relevant findings and changes. Don't pass author preference records. If dispatch or review fails, report what wasn't checked; don't substitute your own verdict.

Present the coverage and consequential findings first, retaining citations, uncertainty and any limits. If nothing conflicts, say what was checked rather than certifying the story. Make clear the result is informational. [Story writing](../story-write-story/SKILL.md) owns automatic checks, state and user decisions.

## Optional first-time reader reaction

Only on explicit request, use a separate fresh `craftsman` with the same registry validation, isolated from conversation history and other reviews. Resolve order before dispatch; keep the plan, canon, mapping and chapter paths out of the reader's context. Supply only the routing fields below and the ordered manuscript text, stripped of frontmatter and editorial material. If isolation isn't possible, say so rather than claiming a blind read.

```yaml
procedure: story-engine-wyrd-story-reviewer
scope: Read only the supplied manuscript text. No story file access.
request: Give a manuscript-only first-time reader reaction, not a formal review.
mode: final-review
inputs:
  story_directory: <routing only, do not open>
  batch_range: <global range of supplied text>
  manuscript: <ordered prose with reader-facing headings>
```

Present the reaction separately. Never use it as a gate, formal batch report or carry-forward context.
