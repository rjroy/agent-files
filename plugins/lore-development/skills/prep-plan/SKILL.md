---
name: prep-plan
description: Use when the user asks to plan work before implementation, including "make a plan", "plan this", "prepare a plan", "prep plan", "plan the implementation", or "break this into steps". Independently develop the implementation approach, scope, sequencing, dependencies, trade-offs, and appropriate validation; optionally save a working plan. Start from the current request, intent, design, brainstorm, or research. This is the primary skill for implementation-planning requests, not verification-planning, which focuses on how to verify a change.
---

# Prep Plan

Plan independently by default. Do not require a planning discussion, a plan
presentation, or approval before proceeding with authorized work. Collaborate
when requested or when a consequential gap remains after investigation. Provide
the plan when the user asks to see it; otherwise use it as working context for
`/implement`, not as a contract or a checkpoint.

**Do not use `EnterPlanMode`.** Planning does not authorize implementation if the
request is limited to planning.

## Process

**Understand the work.** Start from the user's current request. When an intent is supplied, check the proposed plan against its stated problem, outcomes, examples, and preserve/change boundaries. Do not make the intent an exhaustive checklist or demand a coverage matrix. Use the `explorer` or code-exploration agents when they help; inspect relevant code and tests as needed to understand existing behavior, likely change surfaces, and constraints. Treat brainstorms, designs, research, old specs, and plans as context, not instructions that override current direction. Surface material departures and concrete safety or compatibility consequences without making a contradiction with an old artifact a reason to stop.

**Resolve uncertainty.** Make routine technical choices using repository evidence, existing patterns, and the user's constraints. Investigate consequential unknowns and recommend an approach. Ask only when an unresolved choice would materially change the outcome or needs permission the user has not granted. Explain the evidence and trade-off; do not turn ordinary uncertainty into a blocker.

**Choose the approach.** Sketch a coherent path using existing capabilities where they fit. Name affected surfaces and useful sequencing, dependencies, compatibility concerns, and meaningful project-specific validation or review. Keep scope proportionate; tests or other evidence may support several parts of the work, and do not need a one-to-one mapping to goals or artifacts. Revise the approach when evidence reveals a better path. Avoid exhaustive obligation maps, coverage matrices, and ceremonial reconciliation.

**Record if useful.** If a written plan will help the work, save concise, disposable context without waiting for a discussion or approval. Do not require a particular template or mandatory sections. A plan does not lock implementation choices or supersede current direction. Plans and notes are not promoted to reference material.

**Fresh-eyes review.** When an independent review would materially improve the plan, invoke the registered `oracle` agent with this request envelope: `procedure` `plan-reviewer`; `scope` the plan; `request` an independent review of feasibility and fit to current direction; `inputs` the plan path and relevant context; `mode` `initial-review`. Use a fresh invocation for each review. If the agent is unavailable, resolve that procedure through the shared `agent-procedures` base; do not load a retired root prompt directly. Address material findings in proportion to the work; do not repeat broad review or require review ceremony for its own sake. A review cannot make historical artifacts binding or reject a plan only because it departs from them.

If reviewing corrections, use `../../shared/correction-recovery.md` for bounded
retries and recovery.

## Saving

If useful, save to `.lore/local/plans/[feature-name].md` using kebab-case. Before creating any local output, resolve `../../scripts/ensure_local.py` from this skill's installed directory (not the project cwd or a global path), then run it with `python3 <resolved-helper-path> <explicit-project-root>`. Write only after setup succeeds; report setup failure as a blocker for local output rather than falling back to `.lore/work/`. This is required only when writing local output. Load `../../shared/frontmatter-schema.md` from this skill's base directory for common frontmatter and lifecycle rules. Keep enough concrete sequencing and evidence planning to help implementation without exhaustive traceability tables.

Write the body in Markdown. Use a diagram only when it makes meaningful dependencies or trade-offs easier to discuss.
