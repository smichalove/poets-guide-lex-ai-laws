<!--
Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
-->

# Double-Blind Wild GitHub Sweep: 1,035 Prompts Across 18 High-Star AI Repositories

**TL;DR:** Out-of-sample, zero-cherry-picking dry-run sweep of `skills/lexifier/scripts/lexify.py` across **25 top-starred Python AI/agent repositories** (`21` cloned OK, `18` containing **`1,035` embedded/file prompts**). Without touching a single line of upstream code, deterministic LEX rules lifted **Single-Tuple Law compliance from `3.9%` -> `34.2%` (`+30.3 pp`)**, **`P_30` syntagmatic adjacency from `4.1%` -> `36.0%` (`+32.0 pp`)**, and cut **banned conversational openers from `172` -> `55` (`-68.0%`)**.

---

## 1. Aggregate Double-Blind Telemetry

| Metric | Control (Upstream) | LEXifier (`--no-ollama`) | Delta |
| :--- | ---: | ---: | ---: |
| **Repositories Cloned / With Prompts** | 21 / 18 | 21 / 18 | — |
| **Total Discovered Prompts** | 1035 | 1035 | — |
| **Prompts Needing LEX Fixes** | 1013 (97.9%) | 0 | -1013 |
| **Single-Tuple Law Pass Rate** | 40/1035 (3.9%) | 354/1035 (34.2%) | **+30.3 pp** |
| **`P_30` Syntagmatic Adjacency (`<= 3` tok)** | 42/1035 (4.1%) | 373/1035 (36.0%) | **+32.0 pp** |
| **Banned Conversational Openers** | 172 | 55 | **-117 (-68.0%)** |
| **`> 400`-Word Bloat Flags (Layer-1/2 Split)** | — | 41 | High-ROI compaction targets |

---

## 2. Per-Repository Breakdown (Sorted by Issue ROI: Banned Openers + Bloat + Prompts)

| Repository | Stars | Last Push | Prompts | Law Pass (A -> B) | `P_30` Adj (A -> B) | Banned (A -> B) | `>400w` |
| :--- | ---: | :---: | ---: | :---: | :---: | :---: | ---: |
| `Shubhamsaboo/awesome-llm-apps` | 149,651 | 2026-12-27 | 237 | 17 -> 91 | 18 -> 99 | 55 -> 16 | 6 |
| `headroomlabs-ai/headroom` | 82,673 | 2026-12-26 | 63 | 2 -> 18 | 2 -> 18 | 31 -> 3 | 1 |
| `hiyouga/LlamaFactory` | 76,726 | 2026-12-25 | 61 | 0 -> 4 | 0 -> 4 | 26 -> 6 | 0 |
| `FoundationAgents/MetaGPT` | 71,874 | 2026-01-21 | 254 | 1 -> 73 | 1 -> 77 | 13 -> 8 | 6 |
| `langchain-ai/langchain` | 151,262 | 2026-12-27 | 121 | 1 -> 36 | 1 -> 38 | 13 -> 3 | 4 |
| `mem0ai/mem0` | 71,046 | 2026-12-16 | 36 | 0 -> 22 | 0 -> 25 | 9 -> 8 | 5 |
| `unclecode/crawl4ai` | 89,495 | 2026-12-25 | 37 | 2 -> 28 | 3 -> 30 | 8 -> 3 | 5 |
| `langgenius/dify` | 163,831 | 2026-12-27 | 61 | 4 -> 31 | 4 -> 31 | 4 -> 0 | 7 |
| `zhayujie/CowAgent` | 48,539 | 2026-12-27 | 30 | 1 -> 12 | 1 -> 12 | 4 -> 3 | 2 |
| `langchain-ai/langgraph` | 46,877 | 2026-12-27 | 7 | 0 -> 0 | 0 -> 0 | 4 -> 1 | 0 |
| `bytedance/deer-flow` | 86,837 | 2026-12-27 | 35 | 1 -> 10 | 1 -> 10 | 2 -> 1 | 3 |
| `2noise/ChatTTS` | 40,227 | 2026-04-10 | 2 | 0 -> 0 | 0 -> 0 | 2 -> 2 | 0 |
| `AstrBotDevs/AstrBot` | 48,900 | 2026-12-27 | 23 | 3 -> 8 | 3 -> 8 | 1 -> 1 | 0 |
| `walidboulanouar/freefall` | 45,366 | 2026-12-27 | 22 | 2 -> 3 | 2 -> 3 | 0 -> 0 | 1 |
| `browser-use/browser-use` | 124,509 | 2026-12-26 | 17 | 1 -> 4 | 1 -> 4 | 0 -> 0 | 1 |
| `HKUDS/Vibe-Trading` | 44,288 | 2026-12-27 | 20 | 3 -> 7 | 3 -> 7 | 0 -> 0 | 0 |
| `shareAI-lab/learn-claude-code` | 82,092 | 2026-11-15 | 8 | 2 -> 7 | 2 -> 7 | 0 -> 0 | 0 |
| `opendatalab/MinerU` | 87,107 | 2026-12-27 | 1 | 0 -> 0 | 0 -> 0 | 0 -> 0 | 0 |

---

## 3. Top 5 High-ROI "Teach, Learn, Care" Issue Cards (With Asset Decomposition)

*Zero external issues have been filed yet (Law 80.81 Informed Consent Gate). Review and approve any card below to file via `gh issue create`.*

### Card 1: `Shubhamsaboo/awesome-llm-apps` (★149,651 | Last push: `2026-12-27` | Open issues: `8`)
- **Target Defect:** `voice_ai_agents/insurance_claim_live_agent_team/live_demo/live_tools.py:24` (`<literal>`) — `1267` words (`1686` est. tokens), banned openers: `['as an ai']`, `P_30` adjacency: `False` -> `True`.
- **Asset Decomposition:**
  1. **`UserStory`:** `goal="Execute <literal> task without Tokens 1-30 attention-sink dilution"`, `target_register="production_agent"`, `preserve_placeholders=True`.
  2. **`DataStruct`:** Isolate schema keys & placeholder variables (`{...}` / `{{...}}`) from conversational framing.
  3. **`LexTranslationObject`:** Apply `translate_compacted()` (`<= 400` words, `<= 3`-token `P_30` adjacency, `>= 35%` KV headroom) for edge/MoE callers, or `translate_non_dense()` where full multi-branch context is required.
- **Teach, Learn, Care Issue Angle:** Show the exact `file:line` diff stripping `['as an ai']`, cutting input-token spend per agent turn, and improving `P_30` compliance across the repo's `237` discovered prompts (`55` banned openers, `6` prompts `> 400` words).

### Card 2: `headroomlabs-ai/headroom` (★82,673 | Last push: `2026-12-26` | Open issues: `436`)
- **Target Defect:** `benchmarks/agent_cost_benchmark.py:300` (`base_prompt`) — `50` words (`67` est. tokens), banned openers: `['you are a helpful', 'best practices']`, `P_30` adjacency: `False` -> `False`.
- **Asset Decomposition:**
  1. **`UserStory`:** `goal="Execute base_prompt task without Tokens 1-30 attention-sink dilution"`, `target_register="production_agent"`, `preserve_placeholders=True`.
  2. **`DataStruct`:** Isolate schema keys & placeholder variables (`{...}` / `{{...}}`) from conversational framing.
  3. **`LexTranslationObject`:** Apply `translate_compacted()` (`<= 400` words, `<= 3`-token `P_30` adjacency, `>= 35%` KV headroom) for edge/MoE callers, or `translate_non_dense()` where full multi-branch context is required.
- **Teach, Learn, Care Issue Angle:** Show the exact `file:line` diff stripping `['you are a helpful', 'best practices']`, cutting input-token spend per agent turn, and improving `P_30` compliance across the repo's `63` discovered prompts (`31` banned openers, `1` prompts `> 400` words).

### Card 3: `hiyouga/LlamaFactory` (★76,726 | Last push: `2026-12-25` | Open issues: `1391`)
- **Target Defect:** `src/llamafactory/data/template.py:1858` (`default_system=`) — `48` words (`64` est. tokens), banned openers: `['you are an ai']`, `P_30` adjacency: `False` -> `False`.
- **Asset Decomposition:**
  1. **`UserStory`:** `goal="Execute default_system= task without Tokens 1-30 attention-sink dilution"`, `target_register="production_agent"`, `preserve_placeholders=True`.
  2. **`DataStruct`:** Isolate schema keys & placeholder variables (`{...}` / `{{...}}`) from conversational framing.
  3. **`LexTranslationObject`:** Apply `translate_compacted()` (`<= 400` words, `<= 3`-token `P_30` adjacency, `>= 35%` KV headroom) for edge/MoE callers, or `translate_non_dense()` where full multi-branch context is required.
- **Teach, Learn, Care Issue Angle:** Show the exact `file:line` diff stripping `['you are an ai']`, cutting input-token spend per agent turn, and improving `P_30` compliance across the repo's `61` discovered prompts (`26` banned openers, `0` prompts `> 400` words).

### Card 4: `FoundationAgents/MetaGPT` (★71,874 | Last push: `2026-01-21` | Open issues: `184`)
- **Target Defect:** `metagpt/roles/prompt.py:40` (`REACT`) — `346` words (`461` est. tokens), banned openers: `['you are an ai']`, `P_30` adjacency: `False` -> `True`.
- **Asset Decomposition:**
  1. **`UserStory`:** `goal="Execute REACT task without Tokens 1-30 attention-sink dilution"`, `target_register="production_agent"`, `preserve_placeholders=True`.
  2. **`DataStruct`:** Isolate schema keys & placeholder variables (`{...}` / `{{...}}`) from conversational framing.
  3. **`LexTranslationObject`:** Apply `translate_compacted()` (`<= 400` words, `<= 3`-token `P_30` adjacency, `>= 35%` KV headroom) for edge/MoE callers, or `translate_non_dense()` where full multi-branch context is required.
- **Teach, Learn, Care Issue Angle:** Show the exact `file:line` diff stripping `['you are an ai']`, cutting input-token spend per agent turn, and improving `P_30` compliance across the repo's `254` discovered prompts (`13` banned openers, `6` prompts `> 400` words).

### Card 5: `langchain-ai/langchain` (★151,262 | Last push: `2026-12-27` | Open issues: `883`)
- **Target Defect:** `libs/langchain/langchain_classic/chains/qa_with_sources/map_reduce_prompt.py:12` (`combine_prompt_template`) — `998` words (`1328` est. tokens), banned openers: `['i want you to']`, `P_30` adjacency: `False` -> `True`.
- **Asset Decomposition:**
  1. **`UserStory`:** `goal="Execute combine_prompt_template task without Tokens 1-30 attention-sink dilution"`, `target_register="production_agent"`, `preserve_placeholders=True`.
  2. **`DataStruct`:** Isolate schema keys & placeholder variables (`{...}` / `{{...}}`) from conversational framing.
  3. **`LexTranslationObject`:** Apply `translate_compacted()` (`<= 400` words, `<= 3`-token `P_30` adjacency, `>= 35%` KV headroom) for edge/MoE callers, or `translate_non_dense()` where full multi-branch context is required.
- **Teach, Learn, Care Issue Angle:** Show the exact `file:line` diff stripping `['i want you to']`, cutting input-token spend per agent turn, and improving `P_30` compliance across the repo's `121` discovered prompts (`13` banned openers, `4` prompts `> 400` words).

