---
name: simplify
description: Use when the user wants to simplify or clean up code without changing behavior. Accepts standalone scope or bounded findings selected by /refactor within an authorized refactor request.
---

# Simplify

Execute a bounded, behavior-preserving cleanup through delegation; do not edit target code directly.

## Scope and contract

Center execution on the scope authorized by the request, behavior to preserve, and enough evidence to verify preservation. For a `/refactor` handoff, use only the selected in-scope findings: carry their paths, intended structural improvement, preserved behaviors, and checks. No additional user selection, plan, spec, or behavior matrix is required. Findings do not authorize a change in behavior. A requested retirement or other behavior change must be handled separately with the user's authorization; do not disguise it as cleanup. The current user's direction governs over any old artifact, which is context rather than binding authority.

Standalone use remains supported. Resolve scope reliably before dispatch. Load `scope-resolution.md` only when determining Git or file scope; it covers committed and pending work, explicit inputs, replacement/deletion references, and when to ask rather than guess. Include necessary adjacent code/tests without absorbing unrelated work. Never recreate deleted files, mutate commits, or revert unrelated changes.

Simplify duplication, unnecessary scaffolding, or incidental tests only when there is a material maintenance cost in the agreed scope. Do not chase every smell or target a test count. Keep relevant contracts protected; do not make automatic behavior changes or assume test count/apparent lack of use makes behavior obsolete.

## Process

Only one agent edits target files at a time. Select the cleanup agent from `.lore/lore-agents.md` when available, otherwise use the host's general-purpose subagent; do not assume new agent tools. Delegate the agreed scope, improvement, preserved behavior, and verification evidence.

Then run the ordered loop: **cleanup** (delegated edits) → **test** (read-only verification) → **review** (read-only review). Test retained behavior proportionally; test and review return findings, not edits. Give review findings stable IDs. Route bounded corrections to cleanup and request fresh read-only verification with complete finding records and correction diff. Load `../../shared/correction-recovery.md` from this skill's base directory for thresholds, strategy changes, and bounded recovery.

## Output

Writing a local note is optional. If useful, resolve `../../scripts/ensure_local.py` from this skill's installed directory and run `python3 <resolved-helper-path> <explicit-project-root>` before writing under `.lore/local/notes/`. Write only after setup succeeds; do not fall back to `.lore/work/` if setup fails. Load `../../shared/frontmatter-schema.md` from this skill's base directory for common fields and lifecycle rules. Record scope, files processed, simplifications, and failures/resolutions when useful; no note is mandatory.

## When to ask

Investigate scope or behavior uncertainty and recommend a path before asking.
Ask only if a consequential choice remains unresolved or permission is required
for a behavior change. Keep behavior-changing work separate from this workflow.
