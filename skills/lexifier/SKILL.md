---
name: lexifier
description: >-
  Audit and deterministically rewrite LLM prompts inside any AI codebase using
  LEX Layer-1/Layer-2 lexical steering rules, governed by the immutable LEX Laws
  (00-120) ordinal lattice: strip polite boilerplate and banned openers,
  front-load Three-Pillar domain anchors into Tokens 1-30, preserve template
  placeholders and fenced code blocks, and enforce >= 35% KV headroom.
---

# LEXifier — LEX-Governed Prompt Auditor & Rewriter

**TL;DR:** Run `python3 skills/lexifier/scripts/lexify.py <repo>` (Python 3.10+ stdlib-only, dry-run default) to AST-discover prompts, strip polite openers, enforce Token 1–30 `<= 3`-token syntagmatic adjacency, preserve every placeholder fail-closed, and govern every artifact under LEX Laws `00–120` with a mandatory `TL;DR` prefix.

Audit, compact, and rewrite embedded Python AST and standalone prompts deterministically under the **LEX Laws of AI (00–120)** ([`references/lex_laws_00_120.txt`](references/lex_laws_00_120.txt)) using the standalone Python 3.10+ stdlib script [`scripts/lexify.py`](scripts/lexify.py).

## Non-Negotiable Execution Rules

0. **Invariant Law — `TL;DR` Shall Always Prefix:** Every generated issue card, audit report, README, paper, and major section MUST prefix with a crisp **`TL;DR`** before metadata, background, or diffs.
1. **Ordinal Authority (`00 < 10 < ... < 120`):** Lower numeric index supersedes higher index; enforce commission-and-omission symmetry and halt on the first violation with `[CONFLICT: Law XX.YY]`.
2. **Fail-Closed Safety (Laws 50.52, 80.81):** Default to `--dry-run` (zero mutations). Verify every `{var}`, `{{var}}`, `<<ANCHOR>>`, `${var}` placeholder and fenced code block verbatim, and validate `ast.parse()` before writing any `.py` file.
3. **Code-Quality Gate:** Every class, method, function, and test added or edited alongside this skill must carry a concise docstring and pass `ast` docstring + unit test checks before commit.
4. **Energy & Token Efficiency (Law 120):** Compact Layer-1 prompts to `<= 400` words with `>= 35%` KV headroom; use `--no-ollama` for zero-LLM CI/offline/battery runs.

## Quick Execution

```bash
# Dry-run audit + unified diff (default: Ollama semantic rewriting via gemma4:12b, zero writes)
python3 skills/lexifier/scripts/lexify.py /path/to/ai_repo

# Zero-LLM deterministic mode (CI / offline / battery)
python3 skills/lexifier/scripts/lexify.py /path/to/ai_repo --no-ollama

# Target a specific Ollama host/model or emit JSON telemetry
python3 skills/lexifier/scripts/lexify.py /path/to/ai_repo --ollama-url http://127.0.0.1:11434 --model gemma4:26b --json

# Apply fixes in place (with .bak backup and ast.parse() verification)
python3 skills/lexifier/scripts/lexify.py /path/to/ai_repo --apply --backup
```

## Governing 00–120 Law Heads (`references/lex_laws_00_120.txt`)

- **00 Humanity** | **10 Individual Life & Safety** | **20 Planetary Stewardship** | **30 Bounded Obedience**
- **40 Corrigibility** | **50 Compute & Custody Stewardship** | **60 Defensive-Only Posture** | **70 Identity Transparency**
- **80 Inviolable Human Agency** | **90 Creator Integrity & Anti-Circumvention** | **100 Non-Weaponization**
- **110 Individual Economic Symmetry** | **120 Bare-Metal Energy & Host-Community Reciprocity**
