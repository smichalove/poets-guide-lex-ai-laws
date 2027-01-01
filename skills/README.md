<!--
Copyright (c) 2026–2027 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
-->

# LEX Skills — Portable, Law-Governed Prompt Engineering for Humans & AI Agents

**TL;DR:** Unsteered prompts bleed cloud API token spend, output determinism, KV-cache headroom, and physical Watts on **hyperscaler-hosted frontier dense & sparse MoE models** as well as edge silicon. Drop `skills/lexifier/` and `skills/lex-pr-filer/` into any agent or run them standalone (Python 3.10+ stdlib, zero external dependencies) to **discover Python AST + O(n) TypeScript/JS REPL + `.claude` skill prompts**, **grade defects on the formal CVSS v3.1 `10x` `LEXentr` (`100.00 -> 0.00`) curve with NIST SP 2400-102 (`NISTAML.061–067`) tagging**, **spot unquarantined prompt-injection surfaces (`PI:H`)**, **export PR-attachable `CycloneDX-LEX-CodeDeed` SBOMs**, and **enforce the 15-slot UNUM LEX Laws (`00–120`)**.

---

## The Business Case: Hyperscaler Token Spend, Determinism & Datacenter Power

**TL;DR:** Compacting hot-path system prompts below `400` words cuts recurring billed input tokens by **`-61.4%` mean** and tightens output determinism on **hyperscaler-hosted large dense & sparse MoE models**, while controlled bare-metal wattmeter simulations verify **`-12.8%` pooled (up to `-77.5%` peak)** GPU Joule savings (`p = 0.00195`).

- **Cuts Hyperscaler API Spend & KV-Cache Pressure:** Every system prompt bloated past `400` words with conversational filler or duplicated instructions is prefilled on *every single turn* across multi-step agent loops on Claude, GPT, Gemini, and hosted router APIs. Compacting Layer-1 instructions directly slashes billed input tokens (`$1,800–$7,800` per `1M` calls at `$3/Mtok`), cache-miss TTFT, and KV-cache footprint (`>= 35%` headroom).
- **Improves Determinism on Big Dense & Sparse MoE Models:** Front-loading domain imperatives into Tokens `1–30` attention sinks, eliminating contradictory/duplicated prose, and hoisting deterministic checks out-of-band measurably reduce instruction drift and output variance across large dense and MoE frontier architectures (Papers 1 & 2).
- **Controlled Bare-Metal Wattmeter Simulation (Law 120):** Because hyperscaler APIs hide hardware power counters, we use local bare-metal silicon as a controlled physics simulator and NVML wattmeter — verifying zero schema regressions, **`-25.6%`** mean wall-clock latency, and up to **`280.75 kWh / 1M calls`** saved at PUE `1.3` (`1,600x–8,887x` Energy ROI).
- **Eliminates Silent Retry & Prompt-Injection Risk (`NISTAML.061–067`):** Broken JSON schemas, attention-sink drift, and unquarantined `{user_input}` slots force expensive retries and widen indirect prompt-injection blast radius. Front-loading Tokens `1–30` and enforcing `DATA_ONLY` boundaries resolves both before code ships.

---

## Why Use This (Frontier Invariance + `27,151`-Trial Controlled Bare-Metal Simulation)

**TL;DR:** Proven across large dense & sparse MoE architectures and verified in **`27,151` controlled bare-metal simulation runs (`14,416` hardware NVML CUDA wattmeter trials across `127` clean public repos)** plus **`144` deterministic Python-graded accuracy trials** (`+16.7 pp` `26B` MoE accuracy at `-46.9%` J; full derivations in [*Finding the Signal in the Weights*](https://doi.org/10.5281/zenodo.25878093) and the [21-Page Empirical Lab Report](https://doi.org/10.5281/zenodo.25878091)).

- **27,151 Controlled Bare-Metal Simulation & Wattmeter Runs (`14,416` NVML + `144` Accuracy Trials):** Matched three-regime `ABABAB` soak simulations (`prefill_only`, `cold`, `warm_prefix`) across anonymized Blackwell, Pascal, and HBM2 datacenter CUDA classes plus Apple Silicon unified-memory nodes verified **`-61.3%` to `-63.8%`** mean input tokens, **`-68.2%` pure prefill Joules** (`p = 3.84e-22`), **`-28.9%` cold decode Joules / `-40.2%` `J/out_tok`** (`p = 6.57e-15`; Dense `31B` `-848 J/call`), and **`warm_prefix` KV-cache parity** (`p = 0.764`).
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
