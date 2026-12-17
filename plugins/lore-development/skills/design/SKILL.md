---
name: design
description: Use when the user has a specific architecture, tool, or technique in mind and wants to explore whether and how it applies. Not full-feature design but a focused technical investigation of one element. Triggers include "design this", "I want to use X for this", "how should this work technically", and "explore this approach".
---

# Design

The user has something specific in mind: an architecture, a tool, a technique. This skill explores it technically — whether it fits, how it would work, what the tradeoffs are. It can be a slice of a feature, not necessarily the whole thing.

Make routine technical decisions from the evidence. End with a decision or, if
a consequential choice remains the user's, a recommendation that explains the
evidence and trade-off before asking for that choice.

## Saving

Save to `.lore/work/design/[topic].md` using kebab-case. Load `../../shared/frontmatter-schema.md` from this skill's base directory for common frontmatter and lifecycle rules before writing.

Write the body Markdown-first per the "Body Format" section of `../../shared/frontmatter-schema.md (resolved from this skill's base directory)`. Reach for embedded inline HTML when topology or trade-offs need it — inline-SVG architecture or flow diagrams that beat prose, and side-by-side visual comparison of competing options.

After saving, invoke the registered `oracle` with this request envelope:

- `procedure`: `design-reviewer`
- `scope`: the saved design
- `request`: perform an independent review of the design
- `inputs`: the design path and relevant context
- `mode`: `initial-review`

For fallback, resolve that procedure through the shared `agent-procedures` base;
do not load a retired root prompt directly. If findings are corrected, start a
fresh reviewer invocation with `verification` mode, the same procedure and scope,
a request to verify the corrections, and inputs containing the complete
unresolved finding records and changed sections. After those findings close,
start a fresh terminal broad design review using `initial-review` mode.
Corrections from that review receive fresh targeted verification with their
complete finding records and changed sections. Do not reuse a prior reviewer
session or run another broad review unless accepted scope changed.
For unresolved correction loops, follow `../../shared/correction-recovery.md`
from this skill's base directory.
