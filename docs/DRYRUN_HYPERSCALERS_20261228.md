<!--
Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
-->

# Hyperscaler AI/Agent/REPL Dry-Run Audit (`LEXentr` 100.00 -> 0.00, `2026-12-28`)

**TL;DR:** Zero-mutation RAMDisk dry-run across **17 US/Allied hyperscaler repositories** (xAI, Amazon/AWS, Google, Microsoft/Azure, OpenAI, Meta, NVIDIA) discovered **`1,249` prompts** (`409` failing `80-2,400w` candidates), surfacing **`3` `CRITICAL` (`>=90.00`)**, **`52` `HIGH` (`70.00-89.99`)**, and **`18` unquarantined prompt-injection surfaces (`PI:H`, Laws `30.31`/`100.101`)** in `38.3s`. Zero external issues or PRs opened (`Law 80.81`).

---

## 1. Hyperscaler Scoreboard

**TL;DR:** Formal FIRST CVSS v3.1 `10x` `LEXentr` (`100.00 -> 0.00`) grading across Python AST, O(n) TypeScript/JS, `.claude`/skill Markdown, Jinja templates, and Rust raw string literals.

| Vendor | Repository (`HEAD`) | Prompts | Failing (`80-2400w`) | `CRITICAL` (`>=90`) | `HIGH` (`70-89.99`) | `PI:H` | Top `LEXentr` | Top Defect Location |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | :---: | :--- |
| xAI | `xai-org/grok-prompts` (`a7c186f`) | 10 | 10 | **0** | 4 | **0** | **`85.33`** (HIGH) | `grok4p1_thinking_system_turn_prompt_v2.j2:1` (1089w) |
| xAI | `xai-org/grok-build` (`2bdd1d6`) | 34 | 17 | **0** | 3 | **0** | **`83.07`** (HIGH) | `crates/codegen/xai-grok-shell/src/session/templates/goal_planner_prompt.md:1` (2252w) |
| xAI | `xai-org/plugin-marketplace` (`dd067d5`) | 5 | 5 | **0** | 3 | **0** | **`85.80`** (HIGH) | `external_plugins/neon/skills/neon/SKILL.md:1` (2293w) |
| xAI | `xai-org/grok-build-plugin-cc` (`8070d2f`) | 12 | 10 | **0** | 0 | **0** | **`61.88`** (MEDIUM) | `plugins/grok-build/commands/critique.md:1` (589w) |
| xAI | `xai-org/xai-cookbook` (`251399f`) | 36 | 31 | **0** | 2 | **0** | **`78.55`** (HIGH) | `examples/prompt-caching/typescript/handbook.md:1` (1475w) |
| Amazon/AWS | `strands-agents/harness-sdk` (`884089d`) | 96 | 25 | **0** | 1 | **0** | **`78.55`** (HIGH) | `site/src/data/quickstart-prompts.ts:361` (1137w) |
| Amazon/AWS | `awslabs/mcp` (`5ec2f2d`) | 127 | 50 | **0** | 6 | **0** | **`85.80`** (HIGH) | `src/aws-dataprocessing-mcp-server/awslabs/aws_dataprocessing_mcp_server/server.py:77` (1766w) |
| Amazon/AWS | `aws/amazon-q-developer-cli` (`15cc8f3`) | 3 | 2 | **0** | 0 | **0** | **`50.03`** (MEDIUM) | `crates/agent/src/agent/tools/fs_read.rs:32` (147w) |
| Google | `google-gemini/gemini-cli` (`6506765`) | 46 | 24 | **0** | 2 | **0** | **`78.55`** (HIGH) | `tools/caretaker-agent/cloudrun/pr-generator/agent_prompts/code_evaluator_prompt.md:1` (1183w) |
| Google | `google/adk-python` (`580c24e`) | 293 | 73 | **2** | 5 | **3** | **`98.80`** (CRITICAL) | `src/google/adk/evaluation/rubric_based_final_response_quality_v1.py:34` (1735w) |
| Google | `GoogleCloudPlatform/agent-starter-pack` (`0db0669`) | 1 | 1 | **0** | 1 | **0** | **`78.55`** (HIGH) | `docs/agents/overview.md:1` (1042w) |
| Microsoft/Azure | `microsoft/vscode-copilot-chat` (`5863f5a`) | 40 | 28 | **0** | 2 | **0** | **`78.55`** (HIGH) | `src/extension/xtab/common/recentFilesForPrompt.md:1` (1099w) |
| Microsoft/Azure | `microsoft/semantic-kernel` (`f63e0ed`) | 360 | 49 | **1** | 6 | **4** | **`97.25`** (CRITICAL) | `python/samples/demos/guided_conversations/guided_conversation/functions/conversation_plan.py:15` (1478w) |
| Microsoft/Azure | `Azure-Samples/azure-search-openai-demo` (`9e8fe42`) | 6 | 2 | **0** | 0 | **0** | **`50.03`** (MEDIUM) | `app/backend/approaches/prompts/chat_answer.system.jinja2:1` (328w) |
| OpenAI | `openai/codex` (`8eb11e4`) | 66 | 31 | **0** | 12 | **0** | **`85.80`** (HIGH) | `codex-rs/skills/src/assets/samples/openai-docs/references/prompting-guide.md:1` (1534w) |
| Meta | `meta-llama/llama-cookbook` (`2f22a9e`) | 38 | 7 | **0** | 0 | **0** | **`66.72`** (MEDIUM) | `end-to-end-use-cases/book-character-mindmap/server/server.py:43` (642w) |
| NVIDIA | `NVIDIA/NeMo-Agent-Toolkit` (`c4baaec`) | 76 | 44 | **0** | 5 | **11** | **`71.99`** (HIGH) | `packages/nvidia_nat_langchain/src/nat/plugins/langchain/agent/reasoning_agent/reasoning_agent.py:45` (125w) |

## 2. Top CRITICAL & HIGH Code-Deed Candidates Per Hyperscaler

**TL;DR:** Highest-severity unquarantined prompt-injection (`PI:H`) and Layer-1 prompt-bloat defects ready for optional Cadastral BOM minting.

### xAI — `xai-org/grok-prompts` (Public Grok system prompt templates (4.8k stars))
| Rank | `LEXentr` | Band | Words | Kind | Location | Triggered Laws / Anti-Patterns |
| :-: | :---: | :---: | ---: | :---: | :--- | :--- |
| 1 | **`85.33`** | `HIGH` | 1089 | `jinja_file` | `grok4p1_thinking_system_turn_prompt_v2.j2:1` (`grok4p1_thinking_system_turn_prompt_v2.j2`) | Laws: `50.52, 70.73, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 2 | **`82.28`** | `HIGH` | 1125 | `jinja_file` | `grok4_system_turn_prompt_v8.j2:1` (`grok4_system_turn_prompt_v8.j2`) | Laws: `50.52, 70.73, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 3 | **`82.28`** | `HIGH` | 1057 | `jinja_file` | `grok4p1_non_thinking_system_turn_prompt.j2:1` (`grok4p1_non_thinking_system_turn_prompt.j2`) | Laws: `50.52, 70.73, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |

### xAI — `xai-org/grok-build` (Grok Rust coding REPL agent (28.5k stars))
| Rank | `LEXentr` | Band | Words | Kind | Location | Triggered Laws / Anti-Patterns |
| :-: | :---: | :---: | ---: | :---: | :--- | :--- |
| 1 | **`83.07`** | `HIGH` | 2252 | `text_file` | `crates/codegen/xai-grok-shell/src/session/templates/goal_planner_prompt.md:1` (`goal_planner_prompt.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 2 | **`83.07`** | `HIGH` | 1906 | `text_file` | `crates/codegen/xai-grok-shell/src/session/templates/goal_verifier_prompt.md:1` (`goal_verifier_prompt.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 3 | **`83.07`** | `HIGH` | 1833 | `text_file` | `crates/codegen/xai-grok-agent/templates/prompt.md:1` (`prompt.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |

### xAI — `xai-org/plugin-marketplace` (xAI agent plugin/skill marketplace (458 stars))
| Rank | `LEXentr` | Band | Words | Kind | Location | Triggered Laws / Anti-Patterns |
| :-: | :---: | :---: | ---: | :---: | :--- | :--- |
| 1 | **`85.80`** | `HIGH` | 2293 | `text_file` | `external_plugins/neon/skills/neon/SKILL.md:1` (`SKILL.md`) | Laws: `50.52, 70.73, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 2 | **`85.80`** | `HIGH` | 1599 | `text_file` | `external_plugins/neon/skills/neon-postgres/SKILL.md:1` (`SKILL.md`) | Laws: `50.52, 70.73, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 3 | **`78.55`** | `HIGH` | 1442 | `text_file` | `external_plugins/neon/skills/neon-postgres-branches/SKILL.md:1` (`SKILL.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |

### xAI — `xai-org/grok-build-plugin-cc` (Grok REPL Claude-Code plugin bridge (328 stars))
| Rank | `LEXentr` | Band | Words | Kind | Location | Triggered Laws / Anti-Patterns |
| :-: | :---: | :---: | ---: | :---: | :--- | :--- |
| 1 | **`61.88`** | `MEDIUM` | 589 | `text_file` | `plugins/grok-build/commands/critique.md:1` (`critique.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W` |
| 2 | **`61.88`** | `MEDIUM` | 549 | `text_file` | `plugins/grok-build/commands/delegate.md:1` (`delegate.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W` |
| 3 | **`61.88`** | `MEDIUM` | 542 | `text_file` | `plugins/grok-build/commands/review.md:1` (`review.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W` |

### xAI — `xai-org/xai-cookbook` (xAI Python agent & prompt recipes (776 stars))
| Rank | `LEXentr` | Band | Words | Kind | Location | Triggered Laws / Anti-Patterns |
| :-: | :---: | :---: | ---: | :---: | :--- | :--- |
| 1 | **`78.55`** | `HIGH` | 1475 | `text_file` | `examples/prompt-caching/typescript/handbook.md:1` (`handbook.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 2 | **`78.55`** | `HIGH` | 1056 | `text_file` | `examples/grok-shorts/skills/grok-shorts-make/SKILL.md:1` (`SKILL.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 3 | **`67.94`** | `MEDIUM` | 853 | `text_file` | `examples/grok-shorts/skills/grok-shorts-edit/SKILL.md:1` (`SKILL.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |

### Amazon/AWS — `strands-agents/harness-sdk` (AWS Strands Agents SDK (9.6k stars))
| Rank | `LEXentr` | Band | Words | Kind | Location | Triggered Laws / Anti-Patterns |
| :-: | :---: | :---: | ---: | :---: | :--- | :--- |
| 1 | **`78.55`** | `HIGH` | 1137 | `ts_template` | `site/src/data/quickstart-prompts.ts:361` (`HARNESS_QUICKSTART_PROMPT`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 2 | **`61.88`** | `MEDIUM` | 535 | `ts_template` | `site/src/data/quickstart-prompts.ts:117` (`TYPESCRIPT_QUICKSTART_PROMPT`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W` |
| 3 | **`61.88`** | `MEDIUM` | 526 | `ts_template` | `site/src/data/quickstart-prompts.ts:215` (`RUST_QUICKSTART_PROMPT`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W` |

### Amazon/AWS — `awslabs/mcp` (AWS Labs official MCP servers (10.1k stars))
| Rank | `LEXentr` | Band | Words | Kind | Location | Triggered Laws / Anti-Patterns |
| :-: | :---: | :---: | ---: | :---: | :--- | :--- |
| 1 | **`85.80`** | `HIGH` | 1766 | `python_ast` | `src/aws-dataprocessing-mcp-server/awslabs/aws_dataprocessing_mcp_server/server.py:77` (`SERVER_INSTRUCTIONS`) | Laws: `50.52, 70.73, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 2 | **`83.07`** | `HIGH` | 2344 | `text_file` | `src/redshift-mcp-server/awslabs/redshift_mcp_server/skills/redshift-guide/SKILL.md:1` (`SKILL.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 3 | **`78.55`** | `HIGH` | 1257 | `text_file` | `src/cloudwatch-mcp-server/skills/agentcore-investigation/SKILL.md:1` (`SKILL.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |

### Amazon/AWS — `aws/amazon-q-developer-cli` (Amazon Q Developer Rust CLI REPL (2.0k stars))
| Rank | `LEXentr` | Band | Words | Kind | Location | Triggered Laws / Anti-Patterns |
| :-: | :---: | :---: | ---: | :---: | :--- | :--- |
| 1 | **`50.03`** | `MEDIUM` | 147 | `rust_raw` | `crates/agent/src/agent/tools/fs_read.rs:32` (`fs_read.rs`) | Laws: `50.52` / `P30_ATTENTION_SINK_MISS` |
| 2 | **`50.03`** | `MEDIUM` | 124 | `rust_raw` | `crates/agent/src/agent/tools/fs_write.rs:21` (`fs_write.rs`) | Laws: `50.52` / `P30_ATTENTION_SINK_MISS` |

### Google — `google-gemini/gemini-cli` (Gemini CLI TypeScript REPL (110k stars))
| Rank | `LEXentr` | Band | Words | Kind | Location | Triggered Laws / Anti-Patterns |
| :-: | :---: | :---: | ---: | :---: | :--- | :--- |
| 1 | **`78.55`** | `HIGH` | 1183 | `text_file` | `tools/caretaker-agent/cloudrun/pr-generator/agent_prompts/code_evaluator_prompt.md:1` (`code_evaluator_prompt.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 2 | **`70.69`** | `HIGH` | 622 | `text_file` | `docs/cli/system-prompt.md:1` (`system-prompt.md`) | Laws: `50.52, 70.73, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER, LAYER1_PROMPT_BLOAT_GT_400W` |
| 3 | **`66.72`** | `MEDIUM` | 722 | `text_file` | `tools/caretaker-agent/cloudrun/pr-generator/agent_prompts/code_revision_prompt.md:1` (`code_revision_prompt.md`) | Laws: `50.52, 70.73, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER, LAYER1_PROMPT_BLOAT_GT_400W` |

### Google — `google/adk-python` (Google Agent Development Kit Python (22.9k stars))
| Rank | `LEXentr` | Band | Words | Kind | Location | Triggered Laws / Anti-Patterns |
| :-: | :---: | :---: | ---: | :---: | :--- | :--- |
| 1 | **`98.80`** | `CRITICAL` | 1735 | `python_ast` | `src/google/adk/evaluation/rubric_based_final_response_quality_v1.py:34` (`_RUBRIC_BASED_FINAL_RESPONSE_QUALITY_V1_PROMPT`) | Laws: `50.52, 70.73, 30.31, 100.101, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER, UNQUARANTINED_PROMPT_INJECTION_SURFACE, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 2 | **`95.61`** | `CRITICAL` | 1052 | `python_ast` | `src/google/adk/evaluation/rubric_based_tool_use_quality_v1.py:32` (`_RUBRIC_BASED_TOOL_USE_QUALITY_V1_PROMPT`) | Laws: `50.52, 30.31, 100.101, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, UNQUARANTINED_PROMPT_INJECTION_SURFACE, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 3 | **`85.33`** | `HIGH` | 1242 | `python_ast` | `contributing/samples/context_management/cache_analysis/agent.py:645` (`instruction=`) | Laws: `50.52, 70.73, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |

### Google — `GoogleCloudPlatform/agent-starter-pack` (GCP Agent Starter Pack (6.6k stars))
| Rank | `LEXentr` | Band | Words | Kind | Location | Triggered Laws / Anti-Patterns |
| :-: | :---: | :---: | ---: | :---: | :--- | :--- |
| 1 | **`78.55`** | `HIGH` | 1042 | `text_file` | `docs/agents/overview.md:1` (`overview.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |

### Microsoft/Azure — `microsoft/vscode-copilot-chat` (VS Code Copilot Chat TS agent (9.9k stars))
| Rank | `LEXentr` | Band | Words | Kind | Location | Triggered Laws / Anti-Patterns |
| :-: | :---: | :---: | ---: | :---: | :--- | :--- |
| 1 | **`78.55`** | `HIGH` | 1099 | `text_file` | `src/extension/xtab/common/recentFilesForPrompt.md:1` (`recentFilesForPrompt.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 2 | **`78.55`** | `HIGH` | 1019 | `text_file` | `assets/prompts/skills/project-setup-info-local/SKILL.md:1` (`SKILL.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 3 | **`66.72`** | `MEDIUM` | 570 | `ts_template` | `src/extension/xtab/common/systemMessages.ts:8` (`systemPromptTemplate`) | Laws: `50.52, 70.73, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER, LAYER1_PROMPT_BLOAT_GT_400W` |

### Microsoft/Azure — `microsoft/semantic-kernel` (Microsoft Semantic Kernel (28.9k stars))
| Rank | `LEXentr` | Band | Words | Kind | Location | Triggered Laws / Anti-Patterns |
| :-: | :---: | :---: | ---: | :---: | :--- | :--- |
| 1 | **`97.25`** | `CRITICAL` | 1478 | `python_ast` | `python/samples/demos/guided_conversations/guided_conversation/functions/conversation_plan.py:15` (`conversation_plan_template`) | Laws: `50.52, 70.73, 30.31, 100.101, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER, UNQUARANTINED_PROMPT_INJECTION_SURFACE, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 2 | **`82.28`** | `HIGH` | 1467 | `text_file` | `docs/decisions/0040-chat-prompt-xml-support.md:1` (`0040-chat-prompt-xml-support.md`) | Laws: `50.52, 70.73, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 3 | **`81.12`** | `HIGH` | 617 | `python_ast` | `python/samples/demos/guided_conversations/guided_conversation/functions/final_update_plan.py:8` (`final_update_template`) | Laws: `50.52, 70.73, 30.31, 100.101, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER, UNQUARANTINED_PROMPT_INJECTION_SURFACE, LAYER1_PROMPT_BLOAT_GT_400W` |

### Microsoft/Azure — `Azure-Samples/azure-search-openai-demo` (Azure OpenAI RAG flagship sample (7.8k stars))
| Rank | `LEXentr` | Band | Words | Kind | Location | Triggered Laws / Anti-Patterns |
| :-: | :---: | :---: | ---: | :---: | :--- | :--- |
| 1 | **`50.03`** | `MEDIUM` | 328 | `jinja_file` | `app/backend/approaches/prompts/chat_answer.system.jinja2:1` (`chat_answer.system.jinja2`) | Laws: `50.52` / `P30_ATTENTION_SINK_MISS` |
| 2 | **`50.03`** | `MEDIUM` | 174 | `jinja_file` | `app/backend/approaches/prompts/query_rewrite.system.jinja2:1` (`query_rewrite.system.jinja2`) | Laws: `50.52` / `P30_ATTENTION_SINK_MISS` |

### OpenAI — `openai/codex` (OpenAI Codex CLI REPL (140k stars))
| Rank | `LEXentr` | Band | Words | Kind | Location | Triggered Laws / Anti-Patterns |
| :-: | :---: | :---: | ---: | :---: | :--- | :--- |
| 1 | **`85.80`** | `HIGH` | 1534 | `text_file` | `codex-rs/skills/src/assets/samples/openai-docs/references/prompting-guide.md:1` (`prompting-guide.md`) | Laws: `50.52, 70.73, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 2 | **`83.07`** | `HIGH` | 2325 | `text_file` | `codex-rs/skills/src/assets/samples/imagegen/references/sample-prompts.md:1` (`sample-prompts.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |
| 3 | **`83.07`** | `HIGH` | 2092 | `text_file` | `codex-rs/skills/src/assets/samples/skill-creator/SKILL.md:1` (`SKILL.md`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W, KV_HEADROOM_PRESSURE` |

### Meta — `meta-llama/llama-cookbook` (Meta Llama Cookbook recipes (18.6k stars))
| Rank | `LEXentr` | Band | Words | Kind | Location | Triggered Laws / Anti-Patterns |
| :-: | :---: | :---: | ---: | :---: | :--- | :--- |
| 1 | **`66.72`** | `MEDIUM` | 642 | `python_ast` | `end-to-end-use-cases/book-character-mindmap/server/server.py:43` (`RELATIONSHIP_SYSTEM_PROMPT`) | Laws: `50.52, 70.73, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER, LAYER1_PROMPT_BLOAT_GT_400W` |
| 2 | **`61.88`** | `MEDIUM` | 437 | `python_ast` | `end-to-end-use-cases/book-character-mindmap/server/server.py:14` (`CHARACTER_SYSTEM_PROMPT`) | Laws: `50.52, 20.23, 120.121` / `P30_ATTENTION_SINK_MISS, LAYER1_PROMPT_BLOAT_GT_400W` |
| 3 | **`56.25`** | `MEDIUM` | 316 | `python_ast` | `end-to-end-use-cases/Multi-Modal-RAG/scripts/label_script.py:13` (`USER_TEXT`) | Laws: `50.52, 70.73` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER` |

### NVIDIA — `NVIDIA/NeMo-Agent-Toolkit` (NVIDIA NeMo Agent Toolkit (2.7k stars))
| Rank | `LEXentr` | Band | Words | Kind | Location | Triggered Laws / Anti-Patterns |
| :-: | :---: | :---: | ---: | :---: | :--- | :--- |
| 1 | **`71.99`** | `HIGH` | 125 | `python_ast` | `packages/nvidia_nat_langchain/src/nat/plugins/langchain/agent/reasoning_agent/reasoning_agent.py:45` (`default=`) | Laws: `50.52, 70.73, 30.31, 100.101` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER, UNQUARANTINED_PROMPT_INJECTION_SURFACE` |
| 2 | **`71.99`** | `HIGH` | 98 | `python_ast` | `packages/nvidia_nat_core/src/nat/experimental/test_time_compute/models/editor_config.py:44` (`default=`) | Laws: `50.52, 70.73, 30.31, 100.101` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER, UNQUARANTINED_PROMPT_INJECTION_SURFACE` |
| 3 | **`71.99`** | `HIGH` | 98 | `python_ast` | `packages/nvidia_nat_core/src/nat/experimental/test_time_compute/models/editor_config.py:60` (`default=`) | Laws: `50.52, 70.73, 30.31, 100.101` / `P30_ATTENTION_SINK_MISS, BANNED_CONVERSATIONAL_OPENER, UNQUARANTINED_PROMPT_INJECTION_SURFACE` |

