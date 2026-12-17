---
name: refactor
description: Use to diagnose bounded code smells and carry worthwhile behavior-preserving improvements through simplify when refactoring is requested. Assessment-only requests stay read-only.
---

# Refactor

Begin with read-only diagnosis. Distinguish a request to refactor from a request
only to assess refactoring opportunities. A request to refactor authorizes
bounded, behavior-preserving action; an assessment does not authorize edits.

The goal is simplification through the lens of code smells, not to make more
code, abstractions, infrastructure, or tests. Look for opportunities to remove
or consolidate unnecessary responsibilities, indirection, duplication, and
obsolete paths while preserving behavior. Include tests and fixtures: identify
redundant, superseded, or ineffective coverage rather than accumulating more.
Judge proposals by what becomes simpler to understand and maintain, not a
line-count quota. Report test hardening or other additive improvements
separately; they are not simplification merely because they improve quality.

## Scope and investigation

Establish the area or upcoming change from the user's request and conversation.
Resolve scope from that context and evidence; do not infer a large scope from
Git state or sweep the repository by default. If a materially different scope
still seems plausible, recommend a boundary and ask a focused question.

Inspect the relevant implementation, tests, callers, and consumers to understand
what the code does and where maintenance friction occurs. Use code search,
exploration, or a suitable review agent in proportion to the scope. Treat old
plans, designs, and other work artifacts as context only; current user intent
governs.

Use Fowler's code-smell vocabulary as a set of diagnostic cues, not a required
catalog to complete. For example, duplication can cause fixes to diverge;
shotgun surgery can make one change touch many places; speculative generality
can impose abstraction costs without a demonstrated need; lazy elements,
middle men, data clumps, and primitive obsession can obscure responsibilities
or concepts. Long methods, feature envy, message chains, global or mutable
state, and other familiar smells may also be relevant. A loop, switch, data
class, comment, or simple name is not inherently a defect. Consider conflicting
cues and the actual design context rather than treating any pattern as proof.

## Findings and action

Report only findings supported by concrete file and code evidence. Explain the
actual maintenance or future-change cost, then offer a bounded,
behavior-preserving correction option. Ordinary naming or formatting concerns
are not findings unless they cause meaningful cost. No finding is a valid
result; do not invent work to fill a quota.

For assessment only, report the evidence and recommendations without editing or
dispatching cleanup. For a refactor request, select the worthwhile findings
within scope using the evidence and the user's constraints. Hand them directly
to `/simplify` for implementation, verification, and review without a selection
or approval pause. Include the affected files, evidence, intended structural
improvement, behavior to preserve, and checks. Report what changed and how it
was verified. Do not create a spec, matrix, or approval document.

Keep behavior changes separate. Investigate uncertainty about current behavior
before asking; if a material choice remains or a behavior change needs
authorization, explain the trade-off and recommend a path before asking. Do not
block independent behavior-preserving work.
