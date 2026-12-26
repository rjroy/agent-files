# Select and preserve a candidate

The `story-write-story` parent handles this step. Paths below are relative to the validated story directory. Read [the schema](../../docs/story-bible-schema.md) before writing. Never ask a creator or reviewer to decide for the author.

## Read the actual choices

Read the whole sample file. Match its stage, character or global chapter to the current task. Identify each `## Sample N: label` and its full payload, including internal headings, scene breaks and ending. For prose take the text under `### Chapter Prose` through the end of that sample. Distinguish wrapper fields from content; don't split on a heading quoted inside prose. Verify unique IDs, nonempty complete bodies, actual count `k`, and a meaningful differentiator when there are alternatives. Check requested coverage before presenting a set as complete.

Reuse old Verbalized Sampling (VS) files in place, including unpadded filenames and pending or cancelled sets. Preserve original IDs, order, metadata and every option. Ignore legacy probabilities, ranks and diversity fields for decisions; don't compute replacements. If an old count disagrees, inventory the real choices and disclose the discrepancy. If bodies are ambiguous, incomplete or missing, preserve the file, identify the gap and resolve it before selection. Never silently drop alternatives or regenerate a pending set.

## Who chooses

Read the subject's pre-dispatch `generation_notes` and `selection_pending` before applying defaults. Match the actual set to the saved count and variants. One file or one finished option cannot cancel a hold or satisfy a request for multiple drafts. If authority or coverage is unclear, preserve the set and clarify. A request to see one draft first requires presenting it and waiting for approval, even after interruption.

- **Concept and each character:** show every candidate neutrally, with enough of the idea and its consequences to distinguish them and a path to the full text. Wait for explicit author selection or approval, even for one. A request to change an option isn't approval of the result.
- **Chapter:** advance a single finished draft by default. Honor a requested decision point or a pending/cancelled author choice even for one. For multiple finished drafts, present all in file order, identify concrete differences in the writing and provide access to the full drafts. Wait for the author's choice unless they explicitly delegate this decision. If delegated, read all finished texts, choose against the brief and approved plan, and explain the tradeoff using specific passages or moments. No scores or rankings.
- **Short comparison:** compare what's there without generating replacements. A discussion, sketch or excerpt isn't a selected draft. If the author wants a blend or rejects the set, clarify the change only as needed and obtain permission before replacing existing samples. Return the new work through the same gate.

While waiting or on cancellation, retain the stage, file and identity of the choice with `selection_pending: true` in `metadata.json`. Stop without promotion or cleanup. On resume, return to that choice. Record an explicit decision against the exact sample version so an interrupted promotion can be recovered. Reconfirm if the candidate changed.

## Promote the complete selection

Strip only sample packaging. Preserve the creative body verbatim, including formatting. Add schema frontmatter and the canonical heading once; never summarize, improve or silently fill missing content. Validate identity against the plan where applicable. Keep unrelated metadata on authorized updates.

| Story-root input | Parent destination | `current_phase` transition |
| --- | --- | --- |
| `concept-samples.md` | `concept-approved.md` with title, phase, `selected_from`, `selected_sample`, creation date and full concept | `concept-sampling` → `concept-approved` |
| `character-samples-[name].md` | `characters/[role]-[name].md` with `name`, `role`, `created`, `last_updated` and `# Character Profile: [Name]` | `character-sampling` → `character-approved` |
| `chapter-[NN]-samples.md` | `chapter-NN.md` in the [existing manuscript layout](SKILL.md#3-chapters) (new story: `chapters/[part-N/]chapter-NN.md`), with `# Chapter [N]: [Title]` and all selected prose | `prose-sampling` → `prose-approved` |

### Selected chapter frontmatter

Stop if placement is uncertain. Use the global number, approved plan title and target, actual prose count and generation date. On authorized revisions preserve the exact path and any [legacy part-local numbering](../../docs/story-bible-schema.md#reading-older-stories); use the verified global mapping for workflow identity. A finished draft is **not** a reviewed chapter.

```yaml
---
chapter_number: [N]
chapter_title: "[Title from PLAN.md]"
word_count: [actual count]
target_word_count: "[target from PLAN.md]"
generated: "[YYYY-MM-DD]"
quality_checked: false
quality_review_status: pending
status: pending
---
```

## Verify before cleanup

1. Recheck source and destination versions. Don't replace a canonical file without authority for that exact revision. Write, then reread the **entire** destination. Verify path, parsed fields, heading and exact equality to the expected full body, not just length or excerpts. For continuation, also verify the retained original passage.
2. Only after that match, apply the transition, set `selection_pending: false`, and append the subject, sample ID, decision basis and destination to `generation_notes`. Concept promotion leaves `plan_approved: false`; chapter promotion opens pending quality review, marks the chapter incomplete and invalidates any stale results. Reread and verify the saved state against the promoted artifact.
3. Only after both checks remove the unchanged, corresponding workflow sample file, unless the author wants it kept. Never delete unrelated, uncertain or author-edited files. Check cleanup and report leftovers. Any failed write or verification preserves the samples for [recovery](../../utils/agent-error-pattern.md); a cleanup failure alone doesn't undo verified work.
