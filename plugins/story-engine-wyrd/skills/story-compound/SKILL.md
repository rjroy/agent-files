---
name: story-compound
description: On request, remember, show, change, or forget editorial preferences for fiction and game narrative, such as how to write future NPC dialogue. Get explicit approval before writing any changes.
---

# story-compound

Use when the author asks to capture, inspect, correct, or retire editorial guidance. During creative work, follow **Read and reuse** only; that does not start a capture conversation or authorize a write.

## Validate guidance paths

Apply the existing [file validation pattern](../../utils/file-validation-pattern.md) to guidance reads, saves, corrections, and retirements, including standalone use. Resolve the authorized workspace, `.story-state`, any target story root, and the exact guidance path and its existing parents before access. Reject traversal, ambiguous roots, and symlinks or other aliases to canon or another workspace; never read or write through them. Use the validation pattern's path and file checks, not story-bible frontmatter requirements, for these plain Markdown files. Never create anything on a read.

## Capture or change guidance

1. **Identify the author's reason.** Ask what worked or did not, why, and where it should apply, but only for details the author has not supplied. A selection, probability, reviewer finding, accepted-with-issues decision, or lack of objection is not an editorial reason. Don't infer a preference from any of them, including a sample the author explicitly chose.
2. **Separate the decision from the preference.** Write a short rationale for the specific decision in `.story-state/<story>/editorial-notes.md` only if the author wants a story-local record. Put a reusable preference in `.story-state/author-guidance.md` only if the author confirms it should carry forward, and limit its scope to the agreed contexts. A preference meant only for future work on this story belongs in its editorial notes, not the shared file. Use a brief source pointer (e.g., story/chapter or decision label), not manuscript text, samples, or review transcripts. Keep engine bugs, procedure changes, and other tooling improvements out of both files; discuss them separately.
3. **Show the exact proposed change and destination** inside the known story workspace. Wait for explicit approval of that change before creating, editing, or deleting anything. Approval of a story artifact or permission to resume is not approval to save guidance. If declined or unanswered, leave the files as they are.
4. **Recheck immediately before writing.** Revalidate the target and its parents and verify the target is still the same version used for the approved proposal (or still absent for a new file). If it changed, stop without writing; show a fresh proposal after validating the current state and require new approval. Create new files exclusively and reopen saved content to verify the result, as in the validation pattern.

Use ordinary Markdown with a short heading per item. For a reusable entry, include **Preference**, **Why / source**, and **Applies when** (task, format, genre, or explicit exceptions as relevant). Mark reusable entries **Active** or **Retired**; distinguish them from local decision notes, which are historical unless explicitly approved as reusable. For corrections, propose a replacement or narrower scope rather than leaving conflicting active entries. For retirement, propose marking the entry inactive or removing it at the author's request. Neither change is saved without approval.

## Read and reuse

- **Before any guidance read**, apply [Validate guidance paths](#validate-guidance-paths), including when entering this section directly from a standalone skill.
- Read only the known story workspace's `.story-state/author-guidance.md` and, if a target story is known, that story's `editorial-notes.md`. Use the workspace that owns the current `.story-state` (for resume, the one containing the validated story directory). Don't search parent directories or other projects. Skip absent files independently. If the workspace is unclear or the author asks to skip guidance, proceed without it. Do not create files on read.
- Use only active, author-approved entries that clearly apply to the current task. Omit ambiguous, conflicting, retired, or out-of-scope entries. Current author direction, an approved concept or plan, and established canon take precedence; skip guidance that conflicts without silently changing the saved entry. Use guidance as a creative preference, not a new constraint, a sample-ranking rule, or a review criterion.
- For delegated creative work, pass only a short summary of the applicable preferences in the task request. Do not pass the memory files, historical rationale, or permission to edit them. Preserve candidate diversity, selection and approval gates, review criteria and results, and all artifact boundaries; never turn optional guidance into a requirement in creator-generated quality rubrics.
- **On next applicable use**, at the next natural feedback point, briefly name where the preference affected the output and ask whether it helped here, needs narrowing, or should be retired. Don't add a blocking gate or repeat the check for unchanged guidance in the same workflow. Treat silence or a workflow acceptance as no evaluation; never log the outcome or change guidance unless the author approves the proposed edit.
