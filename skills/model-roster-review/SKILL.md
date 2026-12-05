---
name: model-roster-review
description: Review the OpenCode Slim agent model roster using live Artificial Analysis evidence and actual role usage. Use to recommend and discuss model or effort changes, then apply, verify, and optionally commit only approved changes.
---

# Model Roster Review

## 1. Establish the baseline

- Start read-only. Check `git status --short`, the working-tree diff, and the staged diff before proposing changes. Treat existing edits as someone else's work unless their scope is confirmed.
- Use [`config/oh-my-opencode-slim.json`](../../config/oh-my-opencode-slim.json) as the roster source of truth and [`omo-slim-agents/README.md`](../../omo-slim-agents/README.md) for roles and install links. Review the selected preset unless the user names another. Resolve `extends` and root-level `agents` overrides using the installed Slim version's precedence. Note the effective model, variant, and provider route for each role, not just the literal preset entries.
- Check where the installed config link resolves and which preset is in use if observable. Discover `tools.opencode.models` through Code Mode search and prefer it for advertised provider/model IDs and `variants`. It may also report token pricing. Use `opencode models` as a fallback for IDs, not for variant verification. A catalog entry does not establish live inference behavior, account access, or what a running session has loaded. Flag gaps without repairing links or switching presets.
- Check actual usage through recent task evidence or the user's account of the work. Oracle is a routine second opinion here as well as a senior reviewer, and Designer is used frequently. Confirm whether that still holds. Weigh the cost and latency of frequent calls as well as the value of better judgment; don't price Oracle as an emergency-only role or Designer as an occasional extra.

## 2. Check live evidence

- Start the Artificial Analysis (AA) MCP with `artificial_analysis_help`. If authenticated free access is available, make a live read with the free language-model tool. Project only useful fields such as model identity, effort where available, headline indices, latency, token prices, and pagination metadata. Follow pages as needed to check coverage; absence from one page or a truncated reply is not a missing match.
- If the MCP is unavailable or the free data doesn't answer the question, use AA's first-party public model pages, [LLM Leaderboard](https://artificialanalysis.ai/leaderboards/models), and [Coding Agent Leaderboard](https://artificialanalysis.ai/agents/coding-agents). Use provider documentation for route, access, and billing claims. No Pro calls, purchases, installs, or paid inference runs by default. Don't start a full benchmark suite as part of the review.
- Record the source, lookup time, and published methodology version (or say it wasn't available). Separate exact observed model, reasoning effort, benchmark harness, and provider route from local settings. Mark missing or partial matches and unavailable or null fields; don't borrow a score from a sibling variant or assume the published harness or route represents OpenCode Slim. Don't treat different methodology versions as a continuous ranking.
- Label AA token prices as published benchmark-source prices, not the user's subscription cost. Check local plan access, limits, and marginal cost separately; mark them unknown if not verified. Attribute AA and use the data internally under its terms. Summarize relevant findings rather than storing raw responses in the repo or redistributing them.

## 3. Recommend and discuss

Give each affected role its effective incumbent and a retain or change recommendation. For a change, name the exact preset, provider/model ID, and variant; explain the evidence, tradeoff, and any unknowns. Prefer one practical challenger per role. Distinguish choices that optimize for cost or latency, balance them with quality, or favor capability. Retaining the incumbent is a valid recommendation; there are no standing model winners.

| Role | What to weigh |
| --- | --- |
| Orchestrator | Delegation, context handling, and whether handoffs explain decisions and unresolved work. |
| Explorer | Accurate discovery, useful sources, and turnaround on routine research. |
| Oracle | Reliable second opinions on routine work and sound judgment on difficult technical reviews. |
| Fixer | Correct implementation and verification. Use coding-agent results as a proxy, accounting for harness and effort. |
| Designer | Visual and UX judgment, ability to inspect relevant inputs, and iteration speed on frequent work. |
| Creator | Direct creative output that follows the brief and shows usable range. |
| Craftsman | Quality of critique and sustained refinement on complex creative tasks. |

Judge design and creative taste from representative work and user feedback, not aggregate indices. If the decision needs direct evidence, propose one representative incumbent/challenger comparison and explain how to judge it before seeking approval for any paid runs.

Discuss concrete options with the user and revise the proposal as needed. Stop before edits until the user approves the exact scoped changes. Once they do, proceed within that scope without asking again for the same permission.

## 4. Apply and verify

- Edit the repository source only. Preserve unrelated edits, role metadata, permissions, and the active preset unless explicitly approved. Check whether changing an inherited or root setting affects other roles or presets; don't silently widen the approved change.
- Inspect the exact diff against the approved scope, validate the JSON, and confirm the intended effective mappings. Check the installed model catalog and variant support where possible. Use the installed Slim Doctor and equivalent read-only checks where available, without running paid tasks or install or repair commands.
- Report what passed and what remains unverified, including runtime availability or reload if not tested. Don't automatically restart or reload OpenCode.

## 5. Commit only when authorized

Commit only with explicit commit authorization or a governing policy that authorizes it. Stage only approved paths or hunks, even when other edits share a file. Inspect `git diff --cached` and `git status --short` before committing; if approved changes can't be isolated or unrelated staged work would be included, stop and report the conflict without disturbing that work.

Make a local commit with a message that describes the roster change. Verify and report the commit hash and final status, including any unrelated changes left in place. If no commit was authorized, report the verified change as uncommitted. Do not push without separate authorization.
