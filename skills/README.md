<!--
Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
-->

# LEX Skills — Portable, Law-Governed Prompt Engineering for Humans & AI Agents

**TL;DR:** Unsteered prompts bleed accuracy, cloud API dollars, KV-cache headroom, and physical Watts on both local silicon and frontier models. Drop `skills/lexifier/` into any agent or run `lexify.py` standalone (Python 3.10+ stdlib, zero external dependencies) to **discover Python AST + O(n) TypeScript/JS REPL + `.claude` skill prompts**, **grade defects on the formal CVSS v3.1 `10x` `LEXentr` (`100.00 -> 0.00`) curve**, **spot unquarantined prompt-injection surfaces (`PI:H`)**, **export PR-attachable `CycloneDX-LEX-CodeDeed` SBOMs**, and **enforce the 15-slot UNUM LEX Laws (`00–120`)**.

---

## The Business Case: Token Spend & Power Costs

**TL;DR:** Compacting hot-path system prompts below `400` words slashes recurring billed input tokens and reduces bare-metal GPU Joules by `-15.9%` to `-77.5%` (`p = 0.00195`).

- **Cuts Cloud API & Token Bills:** Every system prompt bloated past `400` words with conversational filler is billed on *every single turn* across an agent loop. Compacting system prompts and stripping boilerplate lowers recurring input-token spend and preserves KV-cache headroom (`>= 35%`).
- **Lowers Local Power, Cooling & UPS/Generator Draw:** Faster wall-clock execution (**1.22x–2.46x** on local MoE/Dense silicon) and zero-LLM deterministic passes (`--no-ollama`) directly cut GPU Watt-hours, thermal load, and electricity costs (saving up to **`280.75 kWh / 1M calls`** at PUE `1.3`)—making **Law 120 (Bare-Metal Energy & Host-Community Reciprocity)** a direct financial and planetary win.
- **Eliminates Silent Retry & Prompt-Injection Risk:** Broken JSON schemas, attention-sink drift, and unquarantined `{user_input}` slots force expensive multi-turn retries and widen indirect prompt-injection blast radius. Front-loading Tokens `1–30` and enforcing `DATA_ONLY` boundaries resolves both before code ships.

---

## Why Use This (3,141-Run Bare-Metal Validation)

**TL;DR:** Validated across `3,141` bare-metal silicon runs (`37` sealed Code Deeds, `98.66%` pass rate) across four anonymized silicon families with zero schema regressions.

- **3,141 Bare-Metal Witness Runs (`98.66%` Pass Rate):** Multi-silicon ABABAB soak testing across NVIDIA Blackwell-class GPU, 24 GB Pascal CUDA class, 16 GB datacenter CUDA class, and Apple Silicon unified-memory class demonstrated **`-15.9%` to `-77.5%` GPU Joules** (`Wilcoxon p = 0.00195`) and **1.22x–2.46x** faster local inference (`gemma4:26b` MoE **2.37x**, `gpt-oss:20b` MoE **2.46x**, `gemma4:12b` Dense **1.61x**, `phi4-mini` **1.22x**).
- **Multi-Surface O(n) Discovery:** Extracts prompts across Python AST (`ast.parse()`), TypeScript/JS REPL template literals (linear O(n) scanner skipping `>256 KB`, `.min.js`, and `.bundle.js`), and `.claude/` (`SKILL.md`, `commands/*.md`, `agents/*.md`, `prompts/*.md`).
- **Formal `LEXentr` (`100.00 -> 0.00`) Grading Curve:** Uses the FIRST CVSS v3.1 concave saturation formula scaled `10x` (`CRITICAL >=90`, `HIGH 70-89.99`, `MEDIUM 40-69.99`, `LOW 0.01-39.99`, `NONE 0.00`) mapped to the 15-slot UNUM LEX ordinal lattice (`00–120` + 2 reserved protocol slots), spotting prompt-injection (`PI:H -> PI:Q`) and compaction-ratio drift (`CR`).
- **Fail-Closed AST, Placeholder & Parser-Anchor Custody:** Verifies `{var}`, `{{var}}`, `<<ANCHOR>>`, `${var}`, fenced code blocks, XML tags, and literal parser labels (`FINAL ANSWER:`, `SOURCES:`, `Thought:`, `Action:`, `Observation:`) verbatim, checks `evaluate_readiness()` (`READY_TO_FILE` vs `NEEDS_POLISH`), and requires `ast.parse()` before writing `.py` files.
- **Cadastral Code-Deed BOM & PR-Attachable SBOM (`--sbom-out`):** Exports SHA3-512 sealed `CycloneDX-LEX-CodeDeed` SBOM JSON documenting before/after lexical boundaries, triggered UNUM law slots, and preserved schema keys for direct PR review.

---

## The Perils of Unsteered Prompts (What This Prevents)

**TL;DR:** Prevents attention-sink poisoning, unquarantined prompt injection, second-order blandness drift, KV/Watt bloat, and silent template corruption.

1. **Attention-Sink Poisoning (Tokens `1–30`):** Opening with *"You are an expert AI assistant. Please carefully..."* occupies the highest-leverage attention window with zero-entropy filler, causing small Dense and Sparse MoE models to drift on strict JSON/schema tasks.
2. **Unquarantined Prompt-Injection Surfaces (`PI:H`, Laws `30.31` & `100.101`):** Interpolating `{user_input}`, `{context}`, or `{document}` inside Layer-1 system prompts without an explicit `DATA_ONLY` / `<untrusted_data>` quarantine boundary enables indirect instruction hijacking across REPL and RAG pipelines.
3. **The Second-Order Blandness Trap:** Leaking global mood/style adjectives (`cinematic`, `warm`, `photorealistic`) into Layer-1 system prompts flattens downstream diffusion and prose generation. `lexifier` flags these operators before they ship.
4. **KV-Cache & Watt Bloat (`Law 20.23` & `Law 120.121`):** Uncompacted `> 400`-word system prompts starve context headroom (`< 35%`) and waste physical Joules on local GPUs and edge hardware.
5. **Silent Code & Template Breakage:** Ad-hoc regex or unconstrained LLM rewrites routinely drop `{placeholders}` or parser labels. `lexifier` rejects any LLM rewrite that alters a single placeholder or parser anchor and defaults to **dry-run diffs** (`--apply` required to write).

---

## Available Skills

**TL;DR:** Drop-in portable `lexifier/` skill bundling `SKILL.md`, stdlib-only `scripts/lexify.py`, and immutable `references/lex_laws_00_120.txt`.

| Skill | Purpose | Entry Point |
| :--- | :--- | :--- |
| **`lexifier/`** | Multi-surface AST/O(n)-TS/Markdown prompt auditor, `LEXentr` (`100->0`) grader, PR-SBOM exporter & rewriter | [`lexifier/SKILL.md`](./lexifier/SKILL.md) |
| **`lex-pr-filer/`** | Law `80.81` dry-run upstream PR ticket-bundle builder, custody & Law `90.92` energy holdback verifier, silicon-family witness anonymizer & `CycloneDX-LEX-CodeDeed` PR-SBOM packager | [`lex-pr-filer/SKILL.md`](./lex-pr-filer/SKILL.md) |

### Asset Decomposition Model (`UserStory` -> `DataStruct` -> `LexTranslationObject`)

1. **`UserStory`:** Empirical goal, target register, and non-negotiable invariants (`preserve_placeholders=True`).
2. **`DataStruct`:** Typed `schema_keys`, `allowlist_columns`, `constraints`, and isolated `source_payload`.
3. **`LexTranslationObject`:** Binds `UserStory` + `DataStruct` and exposes **`translate_compacted()`** (single-tuple `<= 400`-word Layer-1 compaction with `<= 3`-token syntagmatic adjacency and `>= 35%` KV headroom) and **`translate_non_dense()`** (full-span Sparse MoE / Layer-2 preservation).

---

## Quick Start (Syndicate Anywhere)

**TL;DR:** Copy `skills/lexifier/` into any agent's skills directory or run `lexify.py` directly on Python 3.10+ with zero external packages.

```bash
# Dry-run audit + LEXentr (100->0) grading + unified diff (default: Ollama semantic rewriting, zero files modified)
python3 skills/lexifier/scripts/lexify.py /path/to/any_ai_repo

# Zero-LLM deterministic mode (CI / offline / generator or battery power)
python3 skills/lexifier/scripts/lexify.py /path/to/any_ai_repo --no-ollama

# Machine-readable JSON telemetry + PR-attachable CycloneDX-LEX-CodeDeed SBOM
python3 skills/lexifier/scripts/lexify.py /path/to/any_ai_repo --no-ollama --json --sbom-out code_deed_sbom.json

# Apply fixes in place (with .bak backups and ast.parse() verification)
python3 skills/lexifier/scripts/lexify.py /path/to/any_ai_repo --apply --backup

# Assemble a Law 80.81 local PR review bundle (dry-run default; add --write-bundle to save locally)
python3 skills/lex-pr-filer/scripts/lex_pr_filer.py \
  --repo owner/repo --file path/to/prompt.md \
  --original orig.md --proposed lex.md --out-dir ./pr_bundle --dry-run
```

See [`AGENTS.md`](./AGENTS.md), [`lexifier/SKILL.md`](./lexifier/SKILL.md), [`lex-pr-filer/SKILL.md`](./lex-pr-filer/SKILL.md), and [`lexifier/references/lex_laws_00_120.txt`](./lexifier/references/lex_laws_00_120.txt) for governance and full CLI options.

---

`#LEXPrompting` `#AIEngineering` `#PromptEngineering` `#SparseMoE` `#LocalLLM` `#Ollama` `#AIAgents` `#AISafety` `#EdgeAI` `#OpenSource` `#SBOM`
