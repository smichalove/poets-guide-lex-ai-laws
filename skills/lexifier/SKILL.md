---
name: lexifier
license: MIT OR Apache-2.0
description: >-
  Audit, LEXentr-grade (CVSS v3.1 10x curve, 100.00 -> 0.00), and deterministically
  rewrite LLM prompts across Python AST, O(n) TypeScript/JS REPLs, and .claude
  skill/command/agent files under the immutable LEX Laws (00-120) 15-slot UNUM
  ordinal lattice: spot prompt-injection surfaces (PI:H) and compaction drift,
  strip banned openers, front-load natural Token 1-30 domain anchors, preserve
  placeholders and parser labels fail-closed, and export PR-attachable
  CycloneDX-LEX-CodeDeed SBOMs.
---

<!--
Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
-->

# LEXifier — LEX-Governed Prompt Auditor, `LEXentr` Grader & Rewriter

**TL;DR:** Run `python3 skills/lexifier/scripts/lexify.py <repo>` (Python 3.10+ stdlib-only, dry-run default) to discover prompts across Python AST, O(n) TypeScript/JS REPLs, and `.claude/` (`SKILL.md`, `commands/*.md`, `agents/*.md`), score defects on the formal CVSS v3.1 `10x` **`LEXentr` (`100.00 -> 0.00`)** curve mapped to the 15-slot UNUM LEX ordinal lattice (`00–120` + 2 reserved protocol slots), spot unquarantined prompt-injection surfaces (`PI:H`), preserve placeholders and parser anchors fail-closed, and emit PR-attachable **`CycloneDX-LEX-CodeDeed` SBOMs** (`--sbom-out`).

Audit, grade, compact, and rewrite embedded and standalone prompts deterministically under the **LEX Laws of AI (00–120)** ([`references/lex_laws_00_120.txt`](references/lex_laws_00_120.txt)) using the standalone Python 3.10+ stdlib script [`scripts/lexify.py`](scripts/lexify.py).

## Non-Negotiable Execution Rules

**TL;DR:** Prefix every artifact with `TL;DR`, enforce `00 -> 120` ordinal precedence, keep dry-run default, verify all placeholders/parser anchors fail-closed, and require frontier-model authoring + human `Law 80.81` sign-off before opening any upstream PR.

0. **Invariant Law — `TL;DR` Shall Always Prefix:** Every generated issue card, PR ticket bundle, audit report, README, paper, and major section MUST prefix with a crisp **`TL;DR`** before metadata, background, or diffs.
1. **Ordinal Authority (`00 < 10 < ... < 120` + 2 Reserved UNUM Slots):** Lower numeric index strictly supersedes higher index; enforce commission-and-omission symmetry and halt on the first violation with `[CONFLICT: Law XX.YY]`.
2. **Multi-Surface O(n) Discovery:** Scan Python AST literals, TypeScript/JS REPL template literals in linear O(n) time (skipping `>256 KB`, `.min.js`, and `.bundle.js` to prevent regex DoS), and `.claude/` (`SKILL.md`, `commands/*.md`, `agents/*.md`, `prompts/*.md`).
3. **Formal `LEXentr` (`100.00 -> 0.00`) Grading & Prompt-Injection Spotting:** Score every prompt on the FIRST CVSS v3.1 concave saturation curve scaled `10x` (`CRITICAL >=90`, `HIGH 70-89.99`, `MEDIUM 40-69.99`, `LOW 0.01-39.99`, `NONE 0.00`), flagging `P30_ATTENTION_SINK_MISS` (`50.52`), `BANNED_CONVERSATIONAL_OPENER` (`70.73`), `UNQUARANTINED_PROMPT_INJECTION_SURFACE` (`PI:H -> PI:Q`, Laws `30.31` & `100.101`), `LAYER1_PROMPT_BLOAT_GT_400W` (`20.23` & `120.121`), and compaction-ratio drift `CR` (`90.91`).
4. **Fail-Closed Safety & Anchor Custody (Laws 50.52, 80.81):** Default to `--dry-run` (zero mutations). Verify every `{var}`, `{{var}}`, `<<ANCHOR>>`, `${var}` placeholder, fenced code block, XML tag, and literal parser label (`FINAL ANSWER:`, `SOURCES:`, `Thought:`, `Action:`, `Observation:`) verbatim; enforce natural Token 1–30 anchors (never robotic `"TASK: ... | MODE:"` headers); flag word inflation or `<15%` retention as `NEEDS_POLISH`; validate `ast.parse()` before writing any `.py` file.
5. **Cadastral Code-Deed BOM & Frontier-Only PR Discipline:** Attach a SHA3-512 `CycloneDX-LEX-CodeDeed` SBOM (`--sbom-out`) and anonymized Silicon-Family-Only telemetry to every upstream PR bundle. Author upstream PR code diffs only with frontier reasoning models (never lightweight models), verify every diff with `git apply --check`, and hold back any non-energy-saving rewrite honestly (`Law 90.92`).
6. **Code-Quality & Energy Gate (Law 120):** Every class, method, function, and test added or edited alongside this skill must carry a concise docstring and pass AST docstring + unit test + `audit_public_hygiene.py` checks. Compact Layer-1 prompts to `<= 400` words with `>= 35%` KV headroom; use `--no-ollama` for zero-LLM CI/offline/battery runs.

## Quick Execution

**TL;DR:** Dry-run by default; pass `--no-ollama` for offline CI, `--sbom-out` to export a PR-attachable Code-Deed SBOM, and `--apply --backup` only after reviewing diffs.

```bash
# Dry-run audit + LEXentr (100->0) grading + unified diff (default: Ollama semantic rewriting, zero writes)
python3 skills/lexifier/scripts/lexify.py /path/to/ai_repo

# Zero-LLM deterministic mode (CI / offline / low-power storm drain)
python3 skills/lexifier/scripts/lexify.py /path/to/ai_repo --no-ollama

# Emit JSON telemetry + PR-attachable CycloneDX-LEX-CodeDeed SBOM
python3 skills/lexifier/scripts/lexify.py /path/to/ai_repo --no-ollama --json --sbom-out code_deed_sbom.json

# Target a specific Ollama host/model
python3 skills/lexifier/scripts/lexify.py /path/to/ai_repo --ollama-url http://127.0.0.1:11434 --model gemma4:26b

# Apply fixes in place (with .bak backup and ast.parse() verification)
python3 skills/lexifier/scripts/lexify.py /path/to/ai_repo --apply --backup
```

## Governing 15-Slot UNUM Lattice (`references/lex_laws_00_120.txt`)

- **00 Humanity** | **10 Individual Life & Safety** | **20 Planetary Stewardship** | **30 Bounded Obedience**
- **40 Corrigibility** | **50 Compute & Custody Stewardship** | **60 Defensive-Only Posture** | **70 Identity Transparency**
- **80 Inviolable Human Agency** | **90 Creator Integrity & Anti-Circumvention** | **100 Non-Weaponization**
- **110 Individual Economic Symmetry** | **120 Bare-Metal Energy & Host-Community Reciprocity**
- **Reserved Slot 14 (`COMMISSION_OMISSION`)** | **Reserved Slot 15 (`ENVELOPE_EXTENSION`)**
