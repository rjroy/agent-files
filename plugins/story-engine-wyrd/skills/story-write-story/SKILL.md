---
name: story-write-story
description: Draft a story, continue a scene or chapter from existing prose or notes, resume a fiction manuscript, or write standalone game narrative such as a journal entry, item lore or a cutscene.
---

# Write a story with the author

For a true personal story or narrative nonfiction, use `writing-nonfiction` unless the author asks to fictionalize it.

“Let's write the story” means build on what the author has settled in conversation or validated materials. Make that concept, world, cast and constraints the substance of relevant `creator` briefs and candidates. Explore only open choices; don't restart brainstorming, require workshops or revive discarded proposals. When the author revisits one idea, show what changes downstream and keep unaffected decisions.

**Choose the form.** For interactive narratives, including persistent story models, state-dependent quest graphs, storylets and route validation or replay, use `story-interactive` instead of manuscript setup. A played branch isn't linear canon unless the author adopts it. For manuscript creation, continuation or work on an existing Wyrd manuscript, follow the workflow below. Neither prior creative work nor “just run with it” approves stored artifacts, resolves pending choices or waives review gates.

**Work inline** for rough prose requested in chat and standalone game narrative, from quick scenes to planning quest outcomes and writing their cutscenes. Use `story-plan-plot` and `story-develop-character` as needed; give `creator` only the requested prose as a bounded inline task. Respect author decisions, length limits, canon, game state and what each character and the player can know on each route. In a known workspace, apply [file validation](../../utils/file-validation-pattern.md) and [Read and reuse](../story-compound/SKILL.md#read-and-reuse); pass only a short summary of relevant approved preferences as optional context. Check each result against the brief and return it here without game implementation, manuscript setup, story-directory procedures, chapter workflow or file or state writes.

Match the work to the request. A flash piece needs a compact plan and a single chapter, not a novel's apparatus. For a limited request, stop at the requested boundary and report the next open decision. Keep the author's wording, constraints and unresolved questions visible to the people doing the work. Ask only for consequential missing direction and required approvals.

## Start or resume

Resolve resource links from this skill's canonical installed directory. Apply [file validation](../../utils/file-validation-pattern.md) throughout. Use the [story bible schema](../../docs/story-bible-schema.md) for state and artifact formats and [recovery](../../utils/agent-error-pattern.md) for failures.

- **Resume first:** recognize continuation intent anywhere in the request. Use the identified `.story-state/[story]/` directory (even before a plan exists) or its `PLAN.md`. Validate the actual location and identity, then [reconcile progress](#resume-from-evidence). Don't treat a resume path as an outline or initialize over existing work. Ask which project only if ambiguous.
- **New story:** take the brief directly or read the supplied source as material. Use the author's format and scale (Flash Fiction, Short Story, Epic or Serialized); clarify if uncertain. [Initialize the story directory](../../utils/story-bible-init.md). Paths below are within that directory unless noted.
- **Both:** before new creative work, follow [story-compound's Read and reuse](../story-compound/SKILL.md#read-and-reuse) in the workspace owning this validated story. Include only relevant, active preferences as a short, non-binding addition to each applicable creator `request`, including retries, expansion, revision and continuation. Never pass guidance files, send guidance to reviewers, alter existing choices, rank samples or make preferences rubric requirements. Use the nonblocking next-use check at a natural feedback point. Selection, silence and quality decisions save nothing. Handle requested guidance edits separately through `story-compound` and its explicit approval.

## Responsibilities

The parent owns decisions with the author, selection, canonical profiles and chapters, canon updates, metadata, review outcomes, final report and cleanup. Delegate creative production to `creator`; reviews go to `craftsman`. Use the procedure IDs below, not as agent names. Each child loads its role skill and `agent-procedures`, checks ID and task role against the index, and loads only that procedure and required resources. No recursive delegation.

Every invocation, including retries and revisions, supplies `procedure`, `scope` (task role, exact subject, permitted reads and named outputs or read-only), `request` (intent, deliverable, relevant feedback), and `inputs` including `story_directory` and the stage-specific items below. Supply the stated operation or review mode. Resolve placeholders to actual paths. Authorize no other writes. Inspect returned artifacts yourself, including their full contents, before advancing.

At each meaningful transition, read-modify-write and verify `metadata.json`: use `story_title`, `current_status`, `current_phase`, `selection_pending`, `plan_approved`, dates, counts and concise `generation_notes`. Record enough to identify the subject, decision, reviewed version, open issues and next step after interruption. Preserve unknown fields, prior results and author edits. `current_status` is `in_progress` while working; use `paused` or `error` for a stop, never `complete` just because files exist.

**Before each `operation: sampling` dispatch**, including retries, save and reread the `*-sampling` phase and a `generation_notes` entry for this subject and attempt: sample path, requested count or scope, variants in order, and who chooses (author, explicitly delegated prose choice, or ordinary single-draft promotion). Record any hold for approval even of one draft. Set `selection_pending: true` for author decisions, including such holds. Don't dispatch until the saved intent is verified. Restore it before applying defaults or retrying.

Generate only absent work or authorized replacements, then use [sample-selection.md](sample-selection.md) for every choice, promotion and cleanup. Require `## Sample N: label`, `k` equal to the actual count, a meaningful differentiator for alternatives and `### Chapter Prose` for chapter payloads. Use no probabilities. Favor concise, usable options that differ in what will happen on the page, not synonyms for the same premise.

## 1. Concept and plan

`creator` · bounded development · `procedure: story-engine-wyrd-concept-developer`

1. `operation: sampling` — supply `user_input` (brief and validated material), `format` and `output: concept-samples.md`. Seek distinct concepts only where useful; show who must act, what makes the choice difficult and where it could lead. Stay in `concept-sampling` until the author explicitly chooses or approves, even with one option. Promote to `concept-approved.md`.
2. `operation: approved-concept-expansion` — supply `selected_approved_concept: concept-approved.md`, `format` and `authorized_outputs`: `PLAN.md`, `quality-rubrics.md`, `world-state/mechanics.md`, `plot-threads/thread-status.md`. Request the complete chapter progression, cast, setting constraints, open threads and story-specific criteria. Separate plans from established events. Check all outputs against the approved concept. Rubrics describe intended effects and actual constraints, not taste tests or scores.
3. Sync title, format, total chapters and part structure from the verified plan. Keep `concept-approved` and `plan_approved: false`. Show the author the proposed arc, key characters, consequential turns, scale and full plan path. Cancellation preserves work. **Wait for explicit approval of this plan** and record the approved version with `plan_approved: true` before character or chapter work.

**Before any plan revision or premise replacement**, set `plan_approved: false`, record the requested change and affected output paths in `generation_notes`, and verify the saved update **before any replacement or dispatch**. Reopen concept choice for a premise change. Repeat expansion with the current files and only affected authorized outputs. Reconcile all four artifacts, including unchanged supporting files, against the requested revision. Record completion of the change only once verified. Obtain fresh plan approval, then reconcile dependent work before continuing.

## 2. Characters

`creator` · bounded development · `procedure: story-engine-wyrd-character-builder` · `operation: sampling`

Work through the approved cast one character at a time. Profile protagonists, antagonists and supporting characters with consequential roles; leave incidental figures in scene. In `character-sampling`, supply `character`, `role`, `plan_context`, relevant approved relationships and `output: character-samples-[name].md`. Ask for compact playable profiles; alternatives should lead to different behavior under pressure or distinct voices. Obtain explicit author choice or approval for **each**, even a sole interpretation. After `character-approved`, check the remaining roster before proceeding.

## 3. Chapters

`creator` · bounded writing · `procedure: story-engine-wyrd-prose-writer` · `operation: sampling`

Number new chapters globally across parts, with at least two digits. New stories default to `chapters/[part-N/]chapter-NN.md`. On resume, continue the single existing manuscript layout: flat or in `part-N/`, under `chapters/` or directly at the story root. Preserve existing filenames and resolve the preceding chapter by identity across part boundaries. If layouts conflict or placement is unclear, stop and ask rather than mixing layouts, migrating or guessing.

For old files numbered locally within each part, follow [Reading older stories](../../docs/story-bible-schema.md#reading-older-stories). Establish each `(part, local)` → global number only from an explicit, unambiguous plan or recorded decision; otherwise ask the author before proceeding. Preserve paths and local numbering. Use the verified mapping in memory: confirming identity does not authorize saving it. Continue ordinary state updates, but update `metadata.legacy_chapter_numbers` (legacy part files only, story-relative path → global integer) only with explicit author approval to save the map for compilation. Verify unique global identities alongside ordinary global files. Use the resolved sequence for selections, reviews and checkpoint ranges; preserve existing quality and checkpoint coverage. Never infer offsets, rename or migrate files implicitly.

- In `prose-sampling`, supply `chapter` (number), `plan` and chapter brief, `previous_chapter` except for chapter one, relevant `character_profiles`, current world, timeline and thread context, author constraints and `output: chapter-[NN]-samples.md` at the **story root**. No direct canonical edits.
- Request **one finished chapter** by default. Generate multiple complete drafts only on explicit request, including “show all options” (two if unspecified). A short comparison can use existing passages or describe alternative approaches without rewriting a chapter. For multiple actual drafts the author chooses unless they explicitly delegate; then justify selection from the finished writing, not a score. Follow the selection procedure, including for revisions.
- `prose-approved` means selected, not complete. Obtain quality review immediately. After pass or explicit acceptance, reconcile canon **from the accepted text**: update relevant profile scene records, `world-state/timeline.md`, mechanics and plot threads/status with chapter references. Preserve established facts, distinguish intentions or unreliable claims from events, and surface conflicts instead of rewriting history to mask them. Verify updates before the next checkpoint or chapter.

## 4. Review gates

`craftsman` · read-only review · `procedure: story-engine-wyrd-story-reviewer`

Use a **fresh invocation for exactly one mode** every time, including verification. Supply `story_directory`, exact scope, relevant plan and canon, prior findings and what changed when applicable. For ranges supply ordered paths as `chapters`. Request evidence (path and location where available), the effect on the story or reader, and a distinction between demonstrated defects and optional suggestions. Only demonstrated defects gate quality or continuity. No scores or preference rules. A missing or incomplete review is not a pass. On-demand `story-review-story` and isolated reader reactions are informational, never automatic gates.

Before dispatch, use a tool to compute each chapter's SHA-256 over the exact UTF-8 bytes after the closing YAML delimiter line, including the heading and original line endings. Recompute and compare before applying a result, before recording author acceptance and on resume. On mismatch, disregard the stale outcome, invalidate affected quality, continuity and final reviews even at the same word count, and recheck with a fresh reviewer.

For each new quality decision that permits readiness, first append and verify the [schema](../../docs/story-bible-schema.md#chapter-file-schema) entry in `generation_notes`: `Chapter N quality passed; body SHA-256: <64 hex>` or `Chapter N quality accepted_with_issues; body SHA-256: <64 hex>` using unpadded global N and the reviewed digest. Preserve history and explicit acceptance evidence for that text. Only the latest canonical quality entry per chapter governs; label continuity and final notes separately. Never invent digests or backfill legacy records. A missing legacy digest alone isn't evidence of change.

### Quality — every selected chapter

`mode: quality` — supply `chapter` (actual path) and `rubrics: quality-rubrics.md`. The parent records the outcome for this text in chapter frontmatter and metadata:

| Decision | `quality_checked` | `quality_review_status` | `status` |
| --- | --- | --- | --- |
| Awaiting review | false | pending | pending |
| PASS | true | passed | complete |
| FAIL | false | revision_needed | revision_needed |
| Author explicitly accepts that failure as-is | false | accepted_with_issues | complete |

Count only chapters passed or explicitly accepted in `completed_chapters`, once per chapter. Keep failed, partial and pending chapters in `incomplete_chapters`; remove a marker only when **all** causes for that chapter clear. Never clear unrelated entries. A quality pass does not close a continuity failure.

### Automatic continuity — every 3 chapters

After chapters 3, 6, 9 and so on, including a last chapter on a boundary, stop before continuing. `mode: continuity` — specify automatic checkpoint, global `chapter_range` N−2 through N, ordered chapter paths, relevant story bible and checkpoint context. Record coverage in `continuity_checkpoints` and the actual `{chapter, status, issues_found}` in `continuity_checkpoint_results` for each automatic result. PASS → `passed`; FAIL → `needs_revision` and flag affected chapters incomplete. If the author explicitly accepts specific contradictions as intentional, record `accepted_with_issues` and the decision, retaining findings. Only fully addressed or accepted failures unblock progress. No extra checkpoint for a short remainder.

### Resolve and verify

On FAIL, show the evidence and affected chapters. Pause for directed revision, author edits or explicit acceptance. Keep `quality_issues_found` / `continuity_issues_found` and corresponding `*_issues_resolved` accurate; don't count the same finding again on resume. Only verified fixes count as resolved. **`accepted_with_issues` is not a pass**: preserve failure details, counts and explicit acceptance for the specific text.

For delegated revision invoke a fresh creator with the full chapter task, existing prose as input, findings, requested change and only the sample output. Preserve unaffected writing; reselect before replacement. For manual edits reread the actual saved text. Recount words, reset changed chapters to pending, invalidate stale completion, dependent canon, checkpoint and final results. Obtain fresh quality review for each changed chapter, rebuild affected canon, then rerun affected continuity ranges with fresh reviewers, including the failed checkpoint. Verify the original findings and check for regressions. Resolve all outstanding gates before advancing.

## 5. Final review and delivery

Only after every planned chapter is accounted for, quality and due continuity gates are closed and canon is current, run `mode: final-review`. Use consecutive batches of 3–5 chapters in order, smaller for a short work or remainder. Supply `total_chapters`, global `batch_range` and `chapter_range`, ordered chapter paths and `carry_forward_notes` from the immediately preceding batch (none for the first). Request a report section and updated notes each time, plus the overall assessment in the last batch.

The parent writes and verifies each section and carry-forward notes in `final-review-notes.md` with `review_status: in_progress`. Never skip gaps. If a defect reopens a gate, resolve it through the relevant review process; after changes redo the earliest affected batch and all dependent batches. Optional editorial suggestions remain advisory. Only after verified full coverage, overall assessment and resolution or explicit acceptance of blocking issues set report `review_status: complete`, then `current_status: complete` in metadata. Retain the last approved phase.

Report the title, actual chapter and word totals, manuscript and report locations, remaining concerns and accepted issues. Compilation is separate: use `story-compiler` only when authorized by the author.

## Resume from evidence

Read metadata, decision history, available plan and supporting artifacts, samples, profiles, chapters and report before writing. Use `title`/`status` as legacy fallbacks only when `story_title`/`current_status` are absent. Interpret old format spellings, phase names and status labels by evidence, not as approvals. Preserve unknown values and surface material conflicts. Update `last_session` on validated resume. Work from the **earliest unresolved dependency**, not `completed_chapters + 1`:

1. Restore the subject's saved request, authority and holds **before defaults**, even if interrupted immediately after sample creation. Resolve legacy part identities as above before matching chapters. Reuse old VS choices without ranking, even after cancellation. If both source and destination exist, verify the decision and exact promoted content before finishing any interrupted update. Leave uncertain leftovers untouched. An initial `concept-sampling` without output can start generation; a missing previously recorded choice needs recovery.
2. At **any phase**, check concept approval, all expansion outputs and approval of the current plan separately. For an interrupted revision or changed plan, invalidate any stale approval and follow [plan recovery](../../utils/agent-error-pattern.md) before dependent work. For legacy state without `plan_approved`, require evidence of explicit approval or ask. A plan file alone is not approval. For `character_building` or `character-approved`, reconcile each required profile with its decision.
3. For `chapter_generation`, `prose-approved` or later states, map actual chapters and review records. A finished pending draft needs fresh review, even with legacy `status: complete`. For genuinely partial, draft or incomplete text, ask whether to continue or replace unless already directed. Keep it as read-only creator input; for continuation preserve existing prose exactly. Never delete it first. Reopen stale reviews after edits. Resolve failed or missing quality and due continuity outcomes before new prose; coverage alone isn't a verdict.
4. Even for legacy `final_review_complete`, verify all gates and report coverage. Resume at the first missing or stale batch using the last valid section's saved notes; recover missing context by re-reviewing the necessary preceding batch. Don't duplicate verified work or infer completion from counts alone.
