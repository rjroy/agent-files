---
title: Local Ollama preset on Strix Halo
date: 2026-12-07
status: completed
tags: [ollama, opencode, local-models]
---

# Local Ollama preset on Strix Halo

## Key Findings

- Start with one model across all seven Slim roles. `ollama/qwen4:latest` is already running on this host and is a practical baseline; this is not a quality ranking.
- The 19 GB Inkling download is smaller than the 36 GB Qwen download, but the two runners place weights and allocate context differently. Neither file size nor `ollama ps` alone accounts for all host memory.
- Artificial Analysis gives Qwen4 the higher general Intelligence Index (25 vs. 20), but its free catalog does not report coding or agentic indexes for either. This is not a benchmark of the installed Ollama quantizations.

## Host evidence

`ollama ls`, `ollama show`, `/api/ps`, Ollama 0.40.21's systemd journal, and OpenCode 2.4.5's model inventory were checked on 2026-12-07. Both models support text, vision, tools, and selectable thinking. The loaded context was 262,144 tokens for each runner.

| Installed tag | Disk size | What the runtime reported |
| --- | ---: | --- |
| `qwen4:latest` (56.4B Q4_K_M) | 36 GB | `/api/ps` reported 22.88 GB (21.31 GiB) in `size_vram`. Separately, the llama-server logs reported a large CPU-mapped weight buffer (about 13.1 GiB). |
| `inkling-2-mini:latest` (26.1B IQ4_NL) | 19 GB | The main runner logged 26.1 GiB in Vulkan buffers (including 8.3 GiB for context), before the separate draft-model and vision allocations. At 07:38 the scheduler predicted 34.4 GiB and evicted a resident model; the prediction is not a measured footprint. |

`OLLAMA_KEEP_ALIVE=-1` retains idle runners unless memory pressure forces eviction, and the service is configured for one ordinary parallel request per runner. `d3` is a decision model and does not appear in OpenCode's chat model inventory. No models were loaded or stopped for this investigation.

## Quality evidence and next decision

[Thinking Machines' Inkling 2 Mini release](https://thinkingmachines.ai/news/inkling-2-mini/) reports coding and tool benchmarks, including DeepSWE v1.1 and MCP Atlas. These are vendor results, not measurements of the local IQ4_NL build. [Ollama's Qwen4 35B A3B Q4_K_M tag](https://ollama.com/library/qwen4:35b-a3b-q4_K_M) lists the same model ID (`2590105c1e3f`) as the installed `qwen4:latest`. The [Qwen model card](https://huggingface.co/Qwen/Qwen4-35B-A3B) lists 35B plus 20B n-gram embedding and 2B MTP parameters, explaining why the 35B label and Ollama's 56.4B report do not identify different models.

The Artificial Analysis MCP free language catalog returned [Qwen4 35B A3B (Xhigh)](https://artificialanalysis.ai/models/qwen4-35b-a3b) at 25 and [Inkling 2 Mini](https://artificialanalysis.ai/models/inkling-2-mini) at 20 on its Intelligence Index. Both coding and agentic index fields were null. Use real OpenCode tasks with the same context and effort if the comparison needs to settle coding quality or latency.

[OpenCode's Ollama provider](https://opencode.ai/docs/providers#ollama) already discovers both installed chat models. Slim 3.0.9's installed README documents that a session `/preset` switch affects subagent inference but does not change the main-session model. Leave the default `openai`, cloud preset, permissions, and grants unchanged if adding an opt-in local preset.
