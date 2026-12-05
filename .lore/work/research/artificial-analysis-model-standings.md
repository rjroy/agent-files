---
title: Artificial Analysis as a source for model standings
date: 2026-12-04
status: completed
tags: [model-selection, benchmark, artificial-analysis, opencode]
---

# Artificial Analysis as a source for model standings

## Key Findings

- Artificial Analysis offers a free, authenticated API for internal model comparisons. It gives headline metrics, not individual benchmark scores. The public leaderboards are enough for occasional checks and need no integration.
- Use external standings to shortlist models, not to assign agent roles automatically. A public benchmark can replace the recurring comparison runs without claiming to measure our OpenCode setup.
- Stop routine runs of the local benchmark. For a consequential role change, compare the incumbent and one challenger on a real task, not the full suite.

## Standings checked December 4, 2026

The public [Artificial Analysis LLM Leaderboard](https://artificialanalysis.ai/leaderboards/models) listed Claude Fable 5.2 at `max` and `xhigh` as the Intelligence Index leaders, followed by GPT-6.2 Astra at `max` and Claude Fable 5.2 at `high`. It listed GPT-6 Luna `low` and `non-reasoning` as the fastest by time per task. Those are different leaderboards, not a single recommendation.

The site includes model families used in our presets, including Astra, Sol, Terra, Luna, Kimi K3.1 Pro, and Inkling 2 Small. Seeing a family on the public site does not prove that the free API covers our exact variant or that our provider route delivers the measured performance. The public [Coding Agent Leaderboard](https://artificialanalysis.ai/agents/coding-agents) is a better screen for coding because it compares harness, model, and reasoning effort together. Its tested settings are not ours.

## API and cost

| Access | What it provides |
| --- | --- |
| Free REST | `GET /api/v2/language/models/free`: paginated JSON with model identity, headline indices, model-level performance, and input/output token prices. Requires an organization API key in `x-api-key`; 100 requests per fixed 24-hour quota window. |
| Pro REST | `GET /api/v2/language/models` adds individual benchmark scores and more model-level detail. The separate coding-agent endpoint is also Pro+. Pro gets 500 requests per quota window. The [pricing page](https://artificialanalysis.ai/pricing) displayed **$417/month per seat** when checked. |
| Commercial | Provider-level API data and performance history; custom limits. External redistribution requires appropriate rights. |
| Official MCP | Read-only agent access to the same data under the same plan. [MCP setup](https://artificialanalysis.ai/data-api/docs/mcp) supports interactive sign-in or API keys; signed-in Free access is documented at 200 tool calls per window. This is the option to evaluate before writing a custom OpenCode connector. |

The [API docs](https://artificialanalysis.ai/data-api/docs) say that the old model-level Coding and Agentic Index fields are always `null`, despite the free route's description still listing them. The separate Coding Agent Index is not one of those fields. The docs list Intelligence Index `v5.0.2`; the API reports major/minor only, so record the lookup date and version and don't compare snapshots across methodology changes as if they were identical. For any integration, use `performance_v3`: the old performance fields are documented to become `null` on December 10, 2026.

The [API plan page](https://artificialanalysis.ai/data-api) describes free use as internal only, with attribution and no redistribution. Review the [Data Platform Terms](https://artificialanalysiscdn.com/legal/ProDataPlatformTerms.pdf) before persisting snapshots or reusing data outside the team. Prefer the supported API or MCP to scraping.

Verified the public leaderboards and the [OpenAPI contract](https://artificialanalysis.ai/api/v2/openapi). The unauthenticated free request returned HTTP `401`; no authenticated payload, exact preset match, or free-list coverage was verified. To check those with an organization key already set in the environment:

```sh
curl --fail-with-body --silent --show-error \
  'https://artificialanalysis.ai/api/v2/language/models/free?page=1' \
  -H "x-api-key: ${AA_API_KEY:?Set AA_API_KEY first}"
```

Follow pagination when checking coverage. Match returned IDs and slugs to the exact model and reasoning variant where possible; keep route and reasoning setting in the local record.

## What this replaces

The [local benchmark](../../../benchmark/README.md) runs prompts, records checks, and requires blind human grading for subjective cases. Live runs use the actual installed [OpenCode configuration](../../../benchmark/OPENCODE.md), including agents, skills, permissions, and provider accounts. The runner does not enforce a spending cap. The README reports weak agreement between the optional local grader and human scores in an earlier pilot; it is not a dependable substitute for the manual step.

| Local case | What we can infer from external standings |
| --- | --- |
| Coding | External coding and agentic tests can narrow the field. They do not establish that an exact model, reasoning setting, and provider route will pass our tests. |
| Orchestrator handoff | Agentic tests are a rough signal. They do not verify that a handoff states the open decision, backs its claims with evidence, or works with our agents and tools. |
| Technical and creative brainstorming; technical and work conversation | Aggregate scores are not reliable measures of whether a model listens across turns, offers fresh usable ideas, or revises its view when the user clarifies. Judge these only when a role choice warrants it. |

The [checked-in presets](../../../config/oh-my-opencode-slim.json) specify role-specific model IDs and reasoning variants across OpenAI and Ollama routes. Keep provider route and model variant separate from the published benchmark identity. If an exact match is missing, show **not matched**, not a score borrowed from the nearest model name. Local subscription costs, actual availability, and workflow latency need to be checked separately.

## Lowest-maintenance workflow

1. Check standings when choosing a model, not on a schedule. For coding, shortlist on relevant coding-agent results before comparing speed and price. For conversation and creative roles, use standings only to find candidates, not as a proxy for taste.
2. Compare at most one challenger to the incumbent on a representative task when switching matters. Use existing tests for correctness. For orchestration, check whether the handoff names what's unresolved and backs its claims with observed results. For conversation, use a real exchange where the second turn changes the problem.
3. Keep the existing benchmark and results intact but out of routine use. A future lookup should be read-only: no paid model runs, no local prompt or result uploads, and no automatic preset changes. Build it only if the public view is insufficient and the terms cover the intended use.
