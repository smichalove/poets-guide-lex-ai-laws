<!--
Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
-->

# P0 Anthropic REPL & High-Crit CVE Dry-Run Audit (`LEXentr` 100.00 -> 0.00)

**TL;DR:** Zero-mutation RAMDisk dry-run across **11 P0 Anthropic REPL/plugin and high-crit CVE agent repositories** discovered **`1,044` prompts** (`595` failing `80–2,400w` candidates), surfacing **`4` `CRITICAL` (`>=90.00`)** and **`221` `HIGH` (`70.00–89.99`)** `LEXentr` Code Deeds — including **`19` unquarantined prompt-injection surfaces (`Law 30.31` / `Law 100.101`, `PI:H`)**. Zero external GitHub issues or PRs were opened (Law `80.81` draft-only gate).

---

## 1. Executive Summary & UNUM `LEXentr` Grading Curve

**TL;DR:** Scores use the formal FIRST CVSS v3.1 concave saturation curve scaled `10x` to `[0.00, 100.00]` (`90–100 CRITICAL`, `70–89.99 HIGH`, `40–69.99 MEDIUM`, `0.01–39.99 LOW`, `0.00 NONE`) mapped to the 15-slot UNUM LEX ordinal lattice (`00–120` + 2 reserved protocol slots).

| Tier | Repository | Prompts Found | Failing (`80-2400w`) | `CRITICAL` (`>=90`) | `HIGH` (`70-89.99`) | Prompt-Injection (`PI:H`) | Top `LEXentr` (`100->0`) | Context / Reach |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | :---: | :--- |
| `P0-Anthropic` | `anthropics/claude-code` | 3 | 3 | **0** | 0 | **0** | **`67.94` (MEDIUM)** | Flagship TS REPL client (160k+ stars) |
| `P0-Anthropic` | `anthropics/claude-code-action` | 10 | 7 | **0** | 2 | **0** | **`70.69` (HIGH)** | Official GitHub PR reviewer action (11k stars) |
| `P0-Anthropic` | `anthropics/defending-code-reference-harness` | 19 | 15 | **0** | 6 | **0** | **`83.07` (HIGH)** | Security scanning/triage/patching harness (8k stars) |
| `P0-Anthropic` | `anthropics/knowledge-work-plugins` | 276 | 252 | **1** | 131 | **1** | **`98.80` (CRITICAL)** | 1,119 skill/policy prompts (38k stars) |
| `P0-Anthropic` | `anthropics/claude-for-legal` | 161 | 112 | **0** | 59 | **0** | **`83.07` (HIGH)** | Legal workflow plugin suite (10k stars) |
| `P0-Anthropic` | `anthropics/financial-services` | 172 | 119 | **0** | 13 | **0** | **`83.07` (HIGH)** | Financial workflow plugin suite (42k stars) |
| `P1-CVE` | `langflow-ai/langflow` | 44 | 17 | **0** | 6 | **2** | **`78.55` (HIGH)** | CVE-2026-55255 (CVSS 9.9 IDOR) + CVE-2026-33017 (CVSS 9.3 RCE) |
| `P1-CVE` | `BerriAI/litellm` | 124 | 18 | **0** | 1 | **0** | **`78.55` (HIGH)** | 300M-410M+ PyPI/mo | AWS Bedrock / Azure / Vertex proxy |
| `P1-CVE` | `run-llama/llama_index` | 91 | 25 | **1** | 3 | **13** | **`98.60` (CRITICAL)** | 1.6M+ core PyPI/mo | Indirect prompt-injection -> REPL |
| `P1-CVE` | `crewAIInc/crewAI` | 82 | 11 | **0** | 0 | **1** | **`69.26` (MEDIUM)** | 2.5M-3.0M PyPI/mo | Multi-agent REPL/tool orchestration |
| `P1-CVE` | `microsoft/autogen` | 62 | 16 | **2** | 0 | **2** | **`97.25` (CRITICAL)** | Azure / Microsoft Agent Framework REPL loops |

---

## 2. Top Adjudicated Code-Deed Candidates Per Repository (Dry-Run Only)

**TL;DR:** Highest-severity prompt-injection (`Law 30.31`/`100.101`) and Layer-1 bloat (`Law 20.23`/`120.121`) Code Deeds queued for Cadastral BOM sealing and PR-SBOM attachment.

### `anthropics/claude-code` (`P0-Anthropic` — Flagship TS REPL client (160k+ stars))

| Rank | `LEXentr` (`100->0`) | Band | Words | Kind | Location (`file:line` / `symbol`) | Triggered UNUM Law Slots & Anti-Patterns |
| :-: | :---: | :---: | ---: | :---: | :--- | :--- |
| 1 | **`67.94`** | `MEDIUM` | 819 | `text_file` | `.claude/commands/triage-issue.md:1` (`triage-issue.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 2 | **`50.03`** | `MEDIUM` | 272 | `text_file` | `.claude/commands/dedupe.md:1` (`dedupe.md`) | Laws: `50.52` / `P30_ATTENTION_SINK_MISS` |
| 3 | **`50.03`** | `MEDIUM` | 134 | `text_file` | `.claude/commands/commit-push-pr.md:1` (`commit-push-pr.md`) | Laws: `50.52` / `P30_ATTENTION_SINK_MISS` |

- **CVSS-Curve Vector:** `LEXentr:1.0/P30:H/BO:N/PI:N/KV:L/CR:N/BL:M/AP:N/HP:S/CTX:H`

### `anthropics/claude-code-action` (`P0-Anthropic` — Official GitHub PR reviewer action (11k stars))

| Rank | `LEXentr` (`100->0`) | Band | Words | Kind | Location (`file:line` / `symbol`) | Triggered UNUM Law Slots & Anti-Patterns |
| :-: | :---: | :---: | ---: | :---: | :--- | :--- |
| 1 | **`70.69`** | `HIGH` | 502 | `text_file` | `.claude/agents/code-quality-reviewer.md:1` (`code-quality-reviewer.md`) | Laws: `50.52, 70.73, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER, LAYER1_PROMPT_BLOAT_GT_400W` |
| 2 | **`70.69`** | `HIGH` | 500 | `text_file` | `.claude/agents/documentation-accuracy-reviewer.md:1` (`documentation-accuracy-reviewer.md`) | Laws: `50.52, 70.73, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER, LAYER1_PROMPT_BLOAT_GT_400W` |
| 3 | **`61.88`** | `MEDIUM` | 476 | `text_file` | `.claude/agents/security-code-reviewer.md:1` (`security-code-reviewer.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W` |

- **CVSS-Curve Vector:** `LEXentr:1.0/P30:H/BO:M/PI:N/KV:L/CR:N/BL:M/AP:N/HP:S/CTX:L`

### `anthropics/defending-code-reference-harness` (`P0-Anthropic` — Security scanning/triage/patching harness (8k stars))

| Rank | `LEXentr` (`100->0`) | Band | Words | Kind | Location (`file:line` / `symbol`) | Triggered UNUM Law Slots & Anti-Patterns |
| :-: | :---: | :---: | ---: | :---: | :--- | :--- |
| 1 | **`83.07`** | `HIGH` | 1931 | `text_file` | `.claude/skills/dnr-respond/SKILL.md:1` (`SKILL.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 2 | **`83.07`** | `HIGH` | 1699 | `text_file` | `.claude/skills/customize/SKILL.md:1` (`SKILL.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 3 | **`83.07`** | `HIGH` | 1615 | `text_file` | `.claude/skills/vuln-scan/SKILL.md:1` (`SKILL.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |

- **CVSS-Curve Vector:** `LEXentr:1.0/P30:H/BO:N/PI:N/KV:H/CR:N/BL:H/AP:N/HP:S/CTX:H`

### `anthropics/knowledge-work-plugins` (`P0-Anthropic` — 1,119 skill/policy prompts (38k stars))

| Rank | `LEXentr` (`100->0`) | Band | Words | Kind | Location (`file:line` / `symbol`) | Triggered UNUM Law Slots & Anti-Patterns |
| :-: | :---: | :---: | ---: | :---: | :--- | :--- |
| 1 | **`98.80`** | `CRITICAL` | 2042 | `text_file` | `legal/skills/legal-response/SKILL.md:1` (`SKILL.md`) | Laws: `50.52, 70.73, 30.31, 100.101, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER, UNQUARANTINED_PROMPT_INJECTION_SURFACE, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 2 | **`88.04`** | `HIGH` | 1984 | `text_file` | `customer-support/skills/draft-response/SKILL.md:1` (`SKILL.md`) | Laws: `50.52, 70.73, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 3 | **`88.04`** | `HIGH` | 1543 | `text_file` | `customer-support/skills/ticket-triage/SKILL.md:1` (`SKILL.md`) | Laws: `50.52, 70.73, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |

- **CVSS-Curve Vector:** `LEXentr:1.0/P30:H/BO:L/PI:H/KV:H/CR:N/BL:H/AP:W/HP:S/CTX:H`

### `anthropics/claude-for-legal` (`P0-Anthropic` — Legal workflow plugin suite (10k stars))

| Rank | `LEXentr` (`100->0`) | Band | Words | Kind | Location (`file:line` / `symbol`) | Triggered UNUM Law Slots & Anti-Patterns |
| :-: | :---: | :---: | ---: | :---: | :--- | :--- |
| 1 | **`83.07`** | `HIGH` | 2196 | `text_file` | `employment-legal/skills/termination-review/SKILL.md:1` (`SKILL.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 2 | **`83.07`** | `HIGH` | 2141 | `text_file` | `employment-legal/skills/international-expansion/SKILL.md:1` (`SKILL.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 3 | **`83.07`** | `HIGH` | 2141 | `text_file` | `regulatory-legal/skills/gap-surfacer/SKILL.md:1` (`SKILL.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |

- **CVSS-Curve Vector:** `LEXentr:1.0/P30:H/BO:N/PI:N/KV:H/CR:N/BL:H/AP:N/HP:S/CTX:H`

### `anthropics/financial-services` (`P0-Anthropic` — Financial workflow plugin suite (42k stars))

| Rank | `LEXentr` (`100->0`) | Band | Words | Kind | Location (`file:line` / `symbol`) | Triggered UNUM Law Slots & Anti-Patterns |
| :-: | :---: | :---: | ---: | :---: | :--- | :--- |
| 1 | **`83.07`** | `HIGH` | 2224 | `text_file` | `plugins/vertical-plugins/investment-banking/skills/strip-profile/SKILL.md:1` (`SKILL.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 2 | **`83.07`** | `HIGH` | 2185 | `text_file` | `claude-for-msft-365-install/commands/debug.md:1` (`debug.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 3 | **`83.07`** | `HIGH` | 1927 | `text_file` | `claude-for-msft-365-install/commands/bootstrap.md:1` (`bootstrap.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |

- **CVSS-Curve Vector:** `LEXentr:1.0/P30:H/BO:N/PI:N/KV:H/CR:N/BL:H/AP:N/HP:S/CTX:H`

### `langflow-ai/langflow` (`P1-CVE` — CVE-2026-55255 (CVSS 9.9 IDOR) + CVE-2026-33017 (CVSS 9.3 RCE))

| Rank | `LEXentr` (`100->0`) | Band | Words | Kind | Location (`file:line` / `symbol`) | Triggered UNUM Law Slots & Anti-Patterns |
| :-: | :---: | :---: | ---: | :---: | :--- | :--- |
| 1 | **`78.55`** | `HIGH` | 1107 | `text_file` | `docs/agents/COMPONENTS.md:1` (`COMPONENTS.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 2 | **`78.55`** | `HIGH` | 1049 | `text_file` | `docs/agents/CONTRACTS.md:1` (`CONTRACTS.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 3 | **`78.55`** | `HIGH` | 990 | `text_file` | `docs/agents/ANTI-PATTERNS.md:1` (`ANTI-PATTERNS.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |

- **CVSS-Curve Vector:** `LEXentr:1.0/P30:H/BO:N/PI:N/KV:M/CR:N/BL:H/AP:N/HP:S/CTX:H`

### `BerriAI/litellm` (`P1-CVE` — 300M-410M+ PyPI/mo | AWS Bedrock / Azure / Vertex proxy)

| Rank | `LEXentr` (`100->0`) | Band | Words | Kind | Location (`file:line` / `symbol`) | Triggered UNUM Law Slots & Anti-Patterns |
| :-: | :---: | :---: | ---: | :---: | :--- | :--- |
| 1 | **`78.55`** | `HIGH` | 1177 | `python_ast` | `litellm/llms/chatgpt/common_utils.py:47` (`CHATGPT_DEFAULT_INSTRUCTIONS`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 2 | **`61.88`** | `MEDIUM` | 745 | `text_file` | `litellm/rust/crates/llms/src/prompt_cache/AGENTS.md:1` (`AGENTS.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W` |
| 3 | **`61.88`** | `MEDIUM` | 661 | `python_ast` | `litellm/router_strategy/complexity_router/capability_classifier.py:30` (`CAPABILITY_CLASSIFIER_SYSTEM_PROMPT`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W` |

- **CVSS-Curve Vector:** `LEXentr:1.0/P30:H/BO:N/PI:N/KV:M/CR:N/BL:H/AP:N/HP:S/CTX:H`

### `run-llama/llama_index` (`P1-CVE` — 1.6M+ core PyPI/mo | Indirect prompt-injection -> REPL)

| Rank | `LEXentr` (`100->0`) | Band | Words | Kind | Location (`file:line` / `symbol`) | Triggered UNUM Law Slots & Anti-Patterns |
| :-: | :---: | :---: | ---: | :---: | :--- | :--- |
| 1 | **`98.60`** | `CRITICAL` | 1189 | `text_file` | `docs/src/content/docs/framework/module_guides/models/prompts/usage_pattern.md:1` (`usage_pattern.md`) | Laws: `50.52, 70.73, 30.31, 100.101, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER, UNQUARANTINED_PROMPT_INJECTION_SURFACE, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 2 | **`78.98`** | `HIGH` | 415 | `python_ast` | `llama-index-core/llama_index/core/query_engine/flare/answer_inserter.py:49` (`DEFAULT_ANSWER_INSERT_PROMPT_TMPL`) | Laws: `50.52, 30.31, 100.101, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, UNQUARANTINED_PROMPT_INJECTION_SURFACE, LAYER1_PROMPT_BLOAT_GT_400W` |
| 3 | **`78.55`** | `HIGH` | 1170 | `text_file` | `docs/src/content/docs/framework/module_guides/deploying/agents/tools.md:1` (`tools.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |

- **CVSS-Curve Vector:** `LEXentr:1.0/P30:H/BO:M/PI:H/KV:M/CR:N/BL:H/AP:W/HP:S/CTX:H`

### `crewAIInc/crewAI` (`P1-CVE` — 2.5M-3.0M PyPI/mo | Multi-agent REPL/tool orchestration)

| Rank | `LEXentr` (`100->0`) | Band | Words | Kind | Location (`file:line` / `symbol`) | Triggered UNUM Law Slots & Anti-Patterns |
| :-: | :---: | :---: | ---: | :---: | :--- | :--- |
| 1 | **`69.26`** | `MEDIUM` | 86 | `python_ast` | `lib/devtools/src/crewai_devtools/docs_check.py:131` (`_TRANSLATE_DOC_PROMPT`) | Laws: `50.52, 30.31, 100.101` / `P30_ATTENTION_SINK_MISS, UNQUARANTINED_PROMPT_INJECTION_SURFACE` |
| 2 | **`56.25`** | `MEDIUM` | 255 | `python_ast` | `lib/crewai-tools/src/crewai_tools/tools/stagehand_tool/example.py:48` (`backstory=`) | Laws: `50.52, 70.73` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER` |
| 3 | **`56.25`** | `MEDIUM` | 202 | `python_ast` | `lib/crewai/src/crewai/experimental/evaluation/metrics/tools_metrics.py:377` (`dict['content']`) | Laws: `50.52, 70.73` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER` |

- **CVSS-Curve Vector:** `LEXentr:1.0/P30:H/BO:N/PI:H/KV:N/CR:N/BL:L/AP:W/HP:S/CTX:L`

### `microsoft/autogen` (`P1-CVE` — Azure / Microsoft Agent Framework REPL loops)

| Rank | `LEXentr` (`100->0`) | Band | Words | Kind | Location (`file:line` / `symbol`) | Triggered UNUM Law Slots & Anti-Patterns |
| :-: | :---: | :---: | ---: | :---: | :--- | :--- |
| 1 | **`97.25`** | `CRITICAL` | 933 | `text_file` | `python/samples/agentchat_graphrag/prompts/community_report.txt:1` (`community_report.txt`) | Laws: `50.52, 70.73, 30.31, 100.101, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER, UNQUARANTINED_PROMPT_INJECTION_SURFACE, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 2 | **`95.61`** | `CRITICAL` | 1178 | `text_file` | `python/samples/agentchat_graphrag/prompts/entity_extraction.txt:1` (`entity_extraction.txt`) | Laws: `50.52, 30.31, 100.101, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, UNQUARANTINED_PROMPT_INJECTION_SURFACE, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 3 | **`66.72`** | `MEDIUM` | 413 | `python_ast` | `python/packages/agbench/src/agbench/linter/coders/oai_coder.py:59` (`dict['content']`) | Laws: `50.52, 70.73, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER, LAYER1_PROMPT_BLOAT_GT_400W` |

- **CVSS-Curve Vector:** `LEXentr:1.0/P30:H/BO:L/PI:H/KV:M/CR:N/BL:H/AP:W/HP:S/CTX:H`

