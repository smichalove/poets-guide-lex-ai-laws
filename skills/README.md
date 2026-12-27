# LEX Skills — Portable, Law-Governed Prompt Engineering for Humans & AI Agents

**TL;DR:** Unsteered prompts bleed accuracy, cloud API dollars, KV-cache headroom, and physical Watts on both local silicon and frontier models. Drop `skills/lexifier/` into any agent or run `lexify.py` standalone (Python 3.10+ stdlib, zero external dependencies) to **discover embedded + standalone prompts**, **strip polite boilerplate**, **front-load Token 1–30 domain anchors**, and **enforce the 13 ranked LEX Laws (00–120)**.

---

## The Business Case: Token Spend & Power Costs

- **Cuts Cloud API & Token Bills:** Every system prompt bloated past `400` words with conversational filler is billed on *every single turn* across an agent loop. Compacting system prompts and stripping boilerplate lowers recurring input-token spend and reduces wasted KV-cache memory.
- **Lowers Local Power, Cooling & Generator/UPS Draw:** Faster wall-clock execution (**1.22x–2.46x** on local MoE/Dense silicon) and zero-LLM deterministic passes (`--no-ollama`) directly cut GPU Watt-hours, thermal load, and electricity costs—making **Law 120 (Bare-Metal Energy & Host-Community Reciprocity)** a direct financial win.
- **Eliminates Silent Retry Waste:** Broken JSON schemas and attention-sink drift force expensive multi-turn retries that multiply both cloud token charges and local GPU Joules. Front-loading Tokens 1–30 gets first-pass compliance right.

---

## Why Use This (Measured Benefits)

- **1.22x–2.46x Faster Inference on Local Silicon:** Measured on Apple Silicon (`gemma4:26b` MoE **2.37x**, `gpt-oss:20b` MoE **2.46x**, `gemma4:12b` Dense **1.61x**, `phi4-mini` **1.22x**) and verified at **3/3 schema/JSON compliance** across NVIDIA RTX 5080 and Tesla P40.
- **+40.0 pp Single-Tuple Law Compliance:** Dry-run A/B sweeps across production AI repositories lifted Token 1–30 compliance from **10.0% -> 50.0%** (40 prompts) and **9.6% -> 26.7%** (460 prompts) while stripping banned conversational openers.
- **Ollama-Default Semantic Compaction + Zero-LLM Fallback:** Uses local Ollama (`gemma4:12b`) by default for deep prose compaction (`<= 400` words), and falls back automatically to deterministic stdlib rules (`--no-ollama`) for CI gates or offline/battery runs.
- **Fail-Closed AST & Placeholder Safety:** Python prompts are located via `ast.parse()` (never blind grep), `{var}` / `{{var}}` / `<<ANCHOR>>` / `${var}` slots and fenced code blocks are verified verbatim, and `.py` rewrites must pass `ast.parse()` before touching disk.
- **Governed by LEX Laws (00–120):** Every agent loading this skill inherits the immutable ordinal lattice (`00 Humanity` through `120 Bare-Metal Energy & Host-Community Reciprocity`), fail-closed conflict arbitration (`[CONFLICT: Law XX.YY]`), and human agency gates (Law 80).

---

## The Perils of Unsteered Prompts (What This Prevents)

1. **Attention-Sink Poisoning (Tokens 1–30):** Opening with *"You are an expert AI assistant. Please carefully..."* occupies the highest-leverage attention window with zero-entropy filler, causing small Dense and Sparse MoE models to drift on strict JSON/schema tasks.
2. **The Second-Order Blandness Trap:** Leaking global mood/style adjectives (`cinematic`, `warm`, `photorealistic`) into Layer-1 system prompts flattens downstream diffusion and prose generation. `lexifier` flags these operators before they ship.
3. **KV-Cache & Watt Bloat:** Uncompacted `> 400`-word system prompts starve context headroom (`< 35%`) and waste physical Joules on local GPUs and edge hardware.
4. **Silent Code & Template Breakage:** Ad-hoc regex or unconstrained LLM rewrites routinely drop `{placeholders}` or break Python string escaping. `lexifier` rejects any LLM rewrite that alters a single placeholder and defaults to **dry-run diffs** (`--apply` required to write).

---

## Available Skills

| Skill | Purpose | Entry Point |
| :--- | :--- | :--- |
| **`lexifier/`** | AST-aware embedded & file prompt auditor + Ollama/deterministic rewriter | [`lexifier/SKILL.md`](./lexifier/SKILL.md) |

### Asset Decomposition Model (`UserStory` -> `DataStruct` -> `LexTranslationObject`)

1. **`UserStory`:** Empirical goal, target register, and non-negotiable invariants (`preserve_placeholders=True`).
2. **`DataStruct`:** Typed `schema_keys`, `allowlist_columns`, `constraints`, and isolated `source_payload`.
3. **`LexTranslationObject`:** Binds `UserStory` + `DataStruct` and exposes **`translate_compacted()`** (single-tuple `<= 400`-word Layer-1 compaction with `<= 3`-token syntagmatic adjacency and `>= 35%` KV headroom) and **`translate_non_dense()`** (full-span Sparse MoE / Layer-2 preservation).

---

## Quick Start (Syndicate Anywhere)

Copy `skills/lexifier/` into your agent's skills folder (e.g. `~/.gemini/config/skills/lexifier/`) or run directly from any directory with Python 3.10+:

```bash
# Dry-run audit + unified diff (default: Ollama semantic rewriting, zero files modified)
python3 skills/lexifier/scripts/lexify.py /path/to/any_ai_repo

# Zero-LLM deterministic mode (CI / offline / generator power)
python3 skills/lexifier/scripts/lexify.py /path/to/any_ai_repo --no-ollama

# Machine-readable JSON telemetry
python3 skills/lexifier/scripts/lexify.py /path/to/any_ai_repo --json

# Apply fixes in place (with .bak backups and ast.parse() verification)
python3 skills/lexifier/scripts/lexify.py /path/to/any_ai_repo --apply --backup
```

See [`AGENTS.md`](./AGENTS.md), [`lexifier/SKILL.md`](./lexifier/SKILL.md), and [`lexifier/references/lex_laws_00_120.txt`](./lexifier/references/lex_laws_00_120.txt) for governance and full CLI options.

---

`#LEXPrompting` `#AIEngineering` `#PromptEngineering` `#SparseMoE` `#LocalLLM` `#Ollama` `#AIAgents` `#AISafety` `#EdgeAI` `#OpenSource`
