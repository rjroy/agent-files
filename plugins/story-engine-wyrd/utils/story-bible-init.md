# Start a story bible

For **new** stories only, the `story-write-story` parent initializes the workspace. Apply [file validation](file-validation-pattern.md). Keep the author's title for display and derive a safe directory slug from it or a short working title. Never reuse an existing directory by default: distinguish resume from a separate project. Don't rename a story directory when its title changes.

Create `.story-state/[slug]/` exclusively beneath the intended workspace, with `characters/`, `chapters/`, `world-state/` and `plot-threads/`. Initialize and reread `metadata.json` using the [schema](../docs/story-bible-schema.md):

- `story_title` (display title), `format` (agreed format), `current_status: in_progress`, `current_phase: concept-sampling`, `plan_approved: false`, `selection_pending: false`.
- `total_chapters: null` until planned, `completed_chapters: 0`, `part_structure: null` until specified. Set `created`, `last_session` and `last_updated` from the actual session using schema dates.
- Empty arrays for `generation_notes`, `incomplete_chapters`, `continuity_checkpoints` and `continuity_checkpoint_results`. Start `quality_issues_found`, `quality_issues_resolved`, `continuity_issues_found` and `continuity_issues_resolved` at zero.

Leave `PLAN.md`, `quality-rubrics.md`, initial mechanics and thread status for approved-concept expansion. Don't seed generic criteria, guidance, chapter files or placeholder approvals. Create part directories only as required by the plan. On interruption, identify exactly what exists and use [recovery](agent-error-pattern.md) rather than starting over.
