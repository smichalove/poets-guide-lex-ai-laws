<!--
Copyright (c) 2026–2027 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
-->

# LEXifier — Portable Prompt Auditor, `LEXentr` Grader & PR-SBOM Engine

**TL;DR:** Drop `skills/lexifier/` into any AI agent or run `python3 skills/lexifier/scripts/lexify.py <repo>` standalone (Python `3.10+` stdlib-only, dry-run default) to discover prompts across Python AST, O(n) TypeScript/JS REPLs, and `.claude/` skills/commands/agents, grade defects on the formal CVSS v3.1 `10x` **`LEXentr` (`100.00 -> 0.00`)** curve mapped to the **15-slot UNUM LEX Laws (`00–120`)**, spot unquarantined prompt-injection surfaces (`PI:H`), preserve `100%` of placeholders and parser anchors fail-closed, and export PR-attachable **`CycloneDX-LEX-CodeDeed` SBOMs** (`--sbom-out`).

![LEXifier Architecture & LEXentr Infographic](assets/lexifier_architecture_infographic.png)

*(Vector source: [`assets/lexifier_architecture_infographic.svg`](assets/lexifier_architecture_infographic.svg))*

---

## Why LEXifier? (3,141-Run Bare-Metal Validation)

**TL;DR:** Verified across `3,141` bare-metal runs (`98.66%` pass rate) spanning four anonymized silicon families: `-15.9%` to `-77.5%` GPU Joules (`Wilcoxon p = 0.00195`), `1.22x–2.46x` faster local inference, and zero schema regressions.

| Capability | Mechanism | Verified Benefit |
| :--- | :--- | :--- |
| **O(n) Multi-Surface Discovery** | Python `ast.parse()`, linear O(n) TypeScript/JS template scanner (skips `>256 KB` / `.min.js` / `.bundle.js`), `.claude/` (`SKILL.md`, `commands/*.md`, `agents/*.md`) | Zero regex backtracking DoS; handles massive multi-language monorepos in seconds |
| **Formal `LEXentr` (`100 -> 0`) Grading** | FIRST CVSS v3.1 concave saturation curve scaled `10x` (`CRITICAL >=90`, `HIGH 70-89.99`, `MEDIUM 40-69.99`, `LOW 0.01-39.99`, `NONE 0.00`) | Quantifies attention-sink misses (`P30`), banned openers, KV bloat, compaction drift (`CR`), and prompt injection (`PI:H`) |
| **Prompt-Injection Spotting (`Laws 30.31 & 100.101`)** | Flags unquarantined `{user_input}`, `{context}`, `{document}`, or `$ARGUMENTS` interpolation slots (`PI:H -> PI:Q`) | Enforces explicit `DATA_ONLY` / `<untrusted_data>` quarantine boundaries before shipping |
| **Fail-Closed Custody (`Laws 50.52 & 80.81`)** | Verbatim sentinel verification of `{var}`, `{{var}}`, `<<ANCHOR>>`, `${var}`, XML tags, fenced code blocks, and parser labels (`FINAL ANSWER:`, `SOURCES:`) + `ast.parse()` gate | Dry-run default (zero writes); rejects any LLM rewrite that alters a single placeholder or breaks Python syntax |
| **Cadastral BOM & PR-SBOM (`--sbom-out`)** | Emits SHA3-512 sealed `CycloneDX-LEX-CodeDeed` JSON documenting before/after boundaries, UNUM law slots, and preserved schema keys | Drop-in compliance artifact for upstream PRs (pairs directly with [`../lex-pr-filer/`](../lex-pr-filer/SKILL.md)) |
| **Energy & Latency Savings (`Law 120`)** | Compacts hot-path Layer-1 prompts to `<= 400` words with `>= 35%` KV headroom and `<= 3`-token syntagmatic adjacency | **`-15.9%` to `-77.5%` GPU Joules** (up to `280.75 kWh / 1M calls` at PUE `1.3`) and **`1.22x–2.46x`** faster local execution |

---

## Quick Start (Zero External Dependencies)

**TL;DR:** Copy `skills/lexifier/` into your agent's skills directory or run `scripts/lexify.py` directly on Python `3.10+` — dry-run by default.

```bash
# 1. Dry-run audit + LEXentr (100->0) grading + unified diff (Ollama semantic default, zero writes)
python3 skills/lexifier/scripts/lexify.py /path/to/any_ai_repo

# 2. Zero-LLM deterministic mode (CI / offline / low-power battery)
python3 skills/lexifier/scripts/lexify.py /path/to/any_ai_repo --no-ollama

# 3. Emit JSON telemetry + SHA3-512 CycloneDX-LEX-CodeDeed PR-SBOM
python3 skills/lexifier/scripts/lexify.py /path/to/any_ai_repo \
  --no-ollama --json --sbom-out code_deed_sbom.json

# 4. Target a specific local Ollama host & model
python3 skills/lexifier/scripts/lexify.py /path/to/any_ai_repo \
  --ollama-url http://127.0.0.1:11434 --model gemma4:26b

# 5. Apply AST-verified rewrites in place (with .bak backups)
python3 skills/lexifier/scripts/lexify.py /path/to/any_ai_repo --apply --backup
```

---

## `LEXentr` (`100.00 -> 0.00`) Severity Bands & 15-Slot UNUM Law Lattice

**TL;DR:** Higher `LEXentr` means higher prompt entropy, energy waste, and injection exposure; `0.00 (NONE)` indicates clean Layer-1 compliance.

| Band | `LEXentr` Score | Primary Anti-Patterns Caught | Governing UNUM Law Slots |
| :---: | :---: | :--- | :--- |
| **`CRITICAL`** | `90.00 – 100.00` | Unquarantined prompt injection (`PI:H`) + severe Layer-1 bloat (`>1,500w`) + `P30` miss | `30.31`, `50.52`, `100.101`, `20.23`, `120.121` |
| **`HIGH`** | `70.00 – 89.99` | Heavy Layer-1 bloat (`>900w`), KV headroom pressure, banned openers, or isolated `PI:H` | `50.52`, `70.73`, `20.23`, `120.121` |
| **`MEDIUM`** | `40.00 – 69.99` | Token `1–30` attention-sink miss (`P30`), `>400w` bloat, or compaction drift (`CR`) | `50.52`, `90.91`, `120.121` |
| **`LOW`** | `0.01 – 39.99` | Minor readiness or retention warnings (`evaluate_readiness`) | `80.81` |
| **`NONE`** | `0.00` | Clean Layer-1 (`<=400w`, `>=35%` KV headroom, `P30` pass, `PI:Q`/`PI:N`, zero banned openers) | All `00–120` invariants satisfied |

---

## Package Contents

**TL;DR:** Self-contained skill directory ready to syndicate into any agent runtime.

```text
skills/lexifier/
├── README.md                                  # Overview, infographic, quick start & LEXentr bands
├── SKILL.md                                   # Agent skill manifest & non-negotiable LEX rules
├── assets/
│   └── lexifier_architecture_infographic.svg  # Visual pipeline & bare-metal KPI infographic
├── references/
│   └── lex_laws_00_120.txt                    # Immutable 00-120 LEX Laws ordinal canon
└── scripts/
    └── lexify.py                              # Standalone Python 3.10+ stdlib auditor & rewriter
```

- **Agent Instructions:** [`SKILL.md`](./SKILL.md)
- **Standalone CLI:** [`scripts/lexify.py`](./scripts/lexify.py)
- **Immutable Law Canon (`00–120`):** [`references/lex_laws_00_120.txt`](./references/lex_laws_00_120.txt)
- **Companion PR Packager:** [`../lex-pr-filer/`](../lex-pr-filer/SKILL.md)
- **Skills Governance & Onboarding:** [`../AGENTS.md`](../AGENTS.md) · [`../README.md`](../README.md) · [`../../llms.txt`](../../llms.txt)
- **2027 Systems Textbook & Empirical Lab Report (CERN Zenodo):** [*Finding the Signal in the Weights* (`10.5281/zenodo.25878093`)](https://doi.org/10.5281/zenodo.25878093) · [*27,151-Trial Empirical Lab Report* (`10.5281/zenodo.25878091`)](https://doi.org/10.5281/zenodo.25878091)

---

## License

Dual-licensed under either of [Apache License 2.0](../../LICENSE-APACHE) or [MIT License](../../LICENSE-MIT), at your option.
