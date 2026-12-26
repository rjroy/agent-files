---
description: Files, approvals and review state for a Wyrd story workspace
version: 2.0.0
created: 2025-11-16
last_updated: 2026-12-25
authored_by:
  - Ronald Roy <gsdwig@gmail.com>
---

# Story Bible Schema Documentation

Use this contract for new stories. For existing work, see [Reading older stories](#reading-older-stories) before writing. Dates are `YYYY-MM-DD`. Examples show file contents, not defaults for the story.

## Directory Structure

```text
.story-state/
  author-guidance.md                optional, shared within this workspace
  <story>/
    metadata.json
    concept-approved.md
    PLAN.md
    quality-rubrics.md
    characters/[role]-[name].md
    chapters/chapter-NN.md          flat layout
    chapters/part-N/chapter-NN.md   alternative layout with parts
    world-state/mechanics.md
    world-state/timeline.md
    plot-threads/thread-status.md
    plot-threads/thread-[name].md
    final-review-notes.md
    editorial-notes.md              optional, story-local
```

Start with metadata and the four directories `characters/`, `chapters/`, `world-state/` and `plot-threads/`. Add files as the corresponding work exists. [Temporary samples](#sample-files) live directly under `<story>/`. Use [validated paths](../utils/file-validation-pattern.md); the directory name is stable even if the display title changes.

Use one chapter layout per new story. `NN` is the **global chapter number**, padded to at least two digits in filenames. If part 1 ends at chapter 8, part 2 starts with `chapters/part-2/chapter-09.md`, `chapter_number: 9`. Order by number, not filename. Part boundaries don't reset review coverage.

The parent handles author decisions, promotion to approved files, state, review records and cleanup. Creator writes only an explicitly assigned sample file (`sampling`) or the named planning outputs of `approved-concept-expansion`. Reviewers return findings without editing files.

## File Schemas

### metadata.json Schema

Initial record:

```json
{
  "story_title": "The Last Crossing",
  "format": "Short Story",
  "created": "2026-12-25",
  "last_session": "2026-12-25",
  "last_updated": "2026-12-25",
  "current_status": "in_progress",
  "current_phase": "concept-sampling",
  "selection_pending": false,
  "plan_approved": false,
  "total_chapters": null,
  "part_structure": null,
  "completed_chapters": 0,
  "incomplete_chapters": [],
  "continuity_checkpoints": [],
  "continuity_checkpoint_results": [],
  "quality_issues_found": 0,
  "quality_issues_resolved": 0,
  "continuity_issues_found": 0,
  "continuity_issues_resolved": 0,
  "generation_notes": []
}
```

`current_status` is `in_progress`, `paused`, `error` or `complete`. `current_phase` identifies the creative work, **not** the review result. A sampling phase starts before its file exists.

| `current_phase` | Meaning |
| --- | --- |
| `concept-sampling` | Initial work or concept choice outstanding. |
| `concept-approved` | Author approved the saved concept. Expansion and plan approval are separate. |
| `character-sampling` | Developing or choosing a particular profile. |
| `character-approved` | Author approved the saved profile. Repeat for other planned profiles. |
| `prose-sampling` | Drafting or choosing a chapter. |
| `prose-approved` | Selected text saved. Check chapter review state before advancing. |

- **Before generation**, save and reread `generation_notes` for the subject, requested draft count and named variants in order, who chooses (author, explicitly delegated parent or ordinary single-draft advancement), and any required stops for approval. Set `selection_pending: true` for an outstanding author choice, even if the author wants to see and approve just one draft. Preserve the hold and any samples on interruption. Clear it only after verifying the chosen destination.
- **On resume**, recover those instructions before applying defaults. Check actual drafts against the request, not just `k`. A lone surviving draft doesn't cancel a requested comparison or author hold. Resolve missing options or unclear authority with the author before advancing.
- `total_chapters` stays `null` until a plan exists. Then match its positive chapter count, title, format and `part_structure` (description or `null`). **Before expansion or revision**, set `plan_approved: false`, record the requested change and affected output paths in `generation_notes`, and verify the saved state. Plan approval is separate from `selection_pending`.
- `completed_chapters` counts distinct chapters with a passing quality review or explicit acceptance of findings. `incomplete_chapters` lists global numbers requiring attention, including interrupted work and blocked reviews. A continuity issue may affect an already quality-reviewed chapter. Clear only the cause addressed; retain the number while another cause remains.
- `generation_notes` is an array of strings. Identify the active character or chapter, selections, approvals, unresolved findings and explicit acceptances so resume doesn't depend on counts or the latest filename. `last_session` dates the session; `last_updated` dates the latest record change.
- Issue counters are cumulative by review type. Count actual findings and fixes, not attempts. Acceptance is **not** a fix. Neither a chapter count nor `prose-approved` completes the story; see [final review](#final-review-notesmd-schema).

## Sample Files

Each temporary Markdown file has YAML frontmatter with `phase`, `story_directory`, `created`, integer `k` (actual number of complete samples) and the identity fields below. Use consecutive `## Sample N: label` headings. Put a differentiator for alternatives and any counts **before** the payload. No probabilities or ranking fields.

| Story-root file | `phase` | Additional fields | Payload |
| --- | --- | --- | --- |
| `concept-samples.md` | `concept-sampling` | `title` | `### Story Concept`, `### Character Summary`, `### Chapter Summary Preview` |
| `character-samples-[name].md` | `character-sampling` | `character_name`, `role` | `### Core Traits`, `### Physical Description`, `### Character Arc`, `### Relationships` |
| `chapter-[NN]-samples.md` | `prose-sampling` | `chapter_number`, `chapter_title`, `target_word_count` | Complete text under `### Chapter Prose` |

```markdown
---
chapter_number: 1
chapter_title: "Toll"
phase: prose-sampling
story_directory: ".story-state/the-last-crossing/"
created: "2026-12-25"
k: 1
target_word_count: "Brief opening"
---
# Chapter 01 Samples

## Sample 1: Exact fare
**Word Count:** 12

### Chapter Prose
I paid the ferryman with my name. He gave me back yours.
```

Concepts and profiles need explicit author approval even when there is only one proposal. Prose defaults to one complete draft. For requested alternatives, the author chooses unless they explicitly delegate that prose choice to the parent, who must read the finished drafts before choosing.

Copy only the exact selected payload. Keep concept and profile section headings and contents; for prose, copy the text beneath the marker, including scene breaks. Exclude sample headers, labels, differentiators and counts. Add the destination's own frontmatter and heading. The parent verifies the saved payload and updated metadata before removing that sample file. Preserve sources on failed writes, uncertain boundaries or outstanding decisions.

### concept-approved.md Schema

```yaml
---
title: "The Last Crossing"
phase: concept-approved
selected_from: concept-samples.md
selected_sample: 1
created: "2026-12-25"
---
```

`selected_sample` is the chosen sample number. Follow `# The Last Crossing - Approved Concept` with the full selected sections. This is the source for expansion, not an approved plan.

### PLAN.md Schema

Expansion may produce `PLAN.md`, `quality-rubrics.md`, `world-state/mechanics.md` and `plot-threads/thread-status.md` only where explicitly authorized. Distinguish planned developments from facts already established in prose.

After expansion or revision, including interrupted work, verify the recorded outputs and reconcile all three supporting files with the current plan and approved concept. Resolve missing, stale or conflicting material before seeking approval. Only explicit approval of this version restores `plan_approved: true`; neither a prior approval nor a saved `PLAN.md` suffices. Reconcile dependent profiles, chapters and reviews before continuing.

```markdown
---
title: "The Last Crossing"
world: "Original"
lens: null
format: "Short Story"
created: "2026-12-25"
total_chapters: 1
part_structure: null
version: "1.0.0"
selected_sample: 1
---
# The Last Crossing - Master Plan

## Story Concept
The ferry takes a name as fare. The narrator receives someone else's in change.

## Character Summary
- Narrator (protagonist): wants to cross without being recognized.
- Ferryman (supporting): collects and redistributes names.

## Chapter Summaries
### Chapter 1: Toll
- Purpose: Reveal the price of anonymity.
- Events: The narrator pays and receives a familiar name.
- Character decisions: Surrender the only name the narrator can claim.
- Plot threads: Establish the fare; leave the other name's owner unknown.
- Word Count Target: Brief opening
```

Use the agreed `format`, the named world or `Original`, and a plan-specific `version`. `lens` and `part_structure` may be absent or null. Retain the source selection number when available. Give each global chapter a title, purpose, events, decisions, thread movement and word target. Identify part membership when used. The target describes this plan's intent, not a universal length check.

### Character File Schema

`characters/[role]-[name].md` uses the character's canonical name and planned role (e.g. `protagonist`, `antagonist`, `supporting`).

```yaml
---
name: "Ferryman"
role: "supporting"
created: "2026-12-25"
last_updated: "2026-12-25"
---
```

Use `# Character Profile: Ferryman` followed by the selected profile sections. A lean profile is valid. Keep any later scene references distinct from planned appearances.

### Chapter File Schema

The parent writes the selected chapter **before review** as follows:

```markdown
---
chapter_number: 1
chapter_title: "Toll"
word_count: 12
target_word_count: "Brief opening"
generated: "2026-12-25"
quality_checked: false
quality_review_status: pending
status: pending
---
# Chapter 1: Toll

I paid the ferryman with my name. He gave me back yours.
```

Count prose alone. Match title, number and target to the plan. Apply review results to the actual saved version; revised text needs a fresh review.

For each new ready outcome, append exactly one of these strings to `generation_notes`:

- `Chapter N quality passed; body SHA-256: <64 hex>`
- `Chapter N quality accepted_with_issues; body SHA-256: <64 hex>`

Replace `N` with the unpadded global chapter number and `<64 hex>` with the 64 hexadecimal digits computed by a tool, never a model. Hash the exact UTF-8 body bytes after the closing YAML delimiter line, including the heading and original line endings, excluding mutable YAML. Preserve history: the latest appended canonical result for that chapter supersedes earlier ones. Other notes are not verdicts.

Compare the digest on resume and compilation. A mismatch requires fresh review. Explicit `quality_checked: false` without `quality_review_status: accepted_with_issues` is unready. Compilation may omit unready text only with explicit approval for partial output. Contradictions or malformed reserved quality records require reconciliation even for partial output.

| State | `status` | `quality_review_status` | `quality_checked` |
| --- | --- | --- | --- |
| Awaiting review | `pending` | `pending` | `false` |
| Interrupted or failed generation | `partial` or `error` | `pending` | `false` |
| Reviewer passed the text | `complete` | `passed` | `true` |
| Failed review awaiting revision | `revision_needed` | `revision_needed` | `false` |
| Author explicitly accepted the findings as-is | `complete` | `accepted_with_issues` | `false` |

### quality-rubrics.md Schema

Use Markdown sections naming the story's intended effects. Describe evidence that would support or undermine each effect. For example: *The reader should understand what the narrator paid without knowing whose name came back. An unexplained fare would obscure the exchange; an unidentified recipient need not.* Review findings cite the passage and explain its effect, not a score or quota.

## Continuity records

Use `created` and `last_updated` in YAML frontmatter for mechanics, timeline and thread index. Cite the chapter where a fact became established.

### world-state/mechanics.md Schema

Record rules, costs, limits and locations. Distinguish exceptions from contradictions and note who knows about them.

### world-state/timeline.md Schema

When chronology needs tracking, record event order, story time, participants and chapter references. Distinguish when an event happened from when it was revealed.

### plot-threads/thread-status.md Schema

Index active, resolved and abandoned threads. Identify open questions, planned developments and payoffs separately from observed progress.

### plot-threads/thread-[name].md Schema

For threads needing detail, use `thread_name`, `status` (`active`, `resolved`, `abandoned`), `introduced` (chapter reference) and `resolved` (global chapter number or `null`) in YAML. Track chapter developments and the actual resolution in the body.

### Automatic checkpoints

Every three chapters, record automatic continuity coverage in `continuity_checkpoints` (e.g. `[3, 6]`) and outcomes in `continuity_checkpoint_results`, for example:

```json
[
  {"chapter": 3, "status": "passed", "issues_found": 0},
  {"chapter": 6, "status": "accepted_with_issues", "issues_found": 1}
]
```

Coverage does not imply success. `needs_revision` blocks continuation; identify affected chapters and retain findings. `accepted_with_issues` requires explicit author acceptance and retains the findings count. Only a passing review earns `passed`. On-demand reviews are informational and do not change state.

### final-review-notes.md Schema

```yaml
---
created: "2026-12-25"
last_updated: "2026-12-25"
review_status: in_progress
---
```

Use a section per reviewed range, e.g. `## Chapters 4–6`. Record evidence, effects, outstanding issues, decisions and concise carry-forward notes. Each batch gets a fresh independent review with the relevant prior notes. Preserve completed ranges on interruption.

Only after all planned chapters, required checkpoints and final batches are accounted for and blocking findings addressed or explicitly accepted may the parent set `review_status: complete` here and `current_status: complete` in metadata. Verify the notes first. Completion does not erase accepted issues.

## Optional editorial guidance

[story-compound](../skills/story-compound/SKILL.md) governs both optional Markdown files. Neither is created on read. Each change requires author approval of the exact text and destination, separate from story approvals.

- `<story>/editorial-notes.md`: historical decision reasons and any explicitly reusable story-only preferences.
- `.story-state/author-guidance.md`: preferences explicitly approved for reuse across applicable stories in this workspace.

Use a short heading per item. Reusable entries have **Preference**, **Why / source** (brief pointer), **Applies when** and **Active** or **Retired** status. Never infer a preference from a selection or review. Guidance is not canon, a ranking rule or a rubric.

## Reading older stories

- Read `title` and `status` as legacy metadata aliases for `story_title` and `current_status`. Preserve existing names, paths, extensions and author edits. If records disagree, surface the conflict rather than silently choosing a value.
- Reconcile phases with saved artifacts and documented decisions. Missing approval fields are not proof of approval or rejection. Preserve verified approvals; ask only about unresolved decisions. A missing legacy digest alone doesn't invalidate a review. A legacy chapter marked `complete` with a pending review is not a pass.
- On resume, continue the single established layout: flat chapters or `part-N/` directories, either at the story root or under `chapters/`. Never silently move files or mix layouts. Resolve competing layouts with the author first.
- Keep pending samples, their numbering and approved content intact. Ignore historical probabilities and ranking metadata. Resume an outstanding choice from the original text; do not regenerate, reorder or migrate it. A leftover sample file alone does not supersede a verified selection.

### Part-local chapter numbers

Older stories may restart at `chapter-01.md` in each part. For resume and review, match each `(part, local number)` to its global position using the planned part boundaries in `PLAN.md` and verified story records. If part 1 spans chapters 1–8, part 2's local chapter 1 is global chapter 9. Never infer offsets from the number of files present. If the sequence is unclear or records disagree, stop and ask the author.

Use the verified global identities in memory for ordering, review ranges and checkpoints. Preserve existing paths, local frontmatter and checkpoint numbering; don't rename, renumber or silently edit files. Only with explicit author approval may the parent save the verified mapping for compilation as an optional `metadata.json` object:

```json
{
  "legacy_chapter_numbers": {
    "chapters/part-2/chapter-01.md": 9
  }
}
```

Keys must be story-relative paths to existing legacy part chapters. Their local `chapter_number` must still match the filename. Values are positive integers within the planned global range. Unmapped chapters retain normal global identity. Validate the combined sequence: reject missing mapped targets, duplicate identities, out-of-range numbers or conflicts with part and chapter order.

## Compilation Output Schema

See [story-compiler](../skills/story-compiler/SKILL.md) for compilation inputs and output format.
