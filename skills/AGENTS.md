<!--
Copyright (c) 2026–2027 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
-->

# AGENTS.md — LEX Portable Skills Governance & Code-Quality Gate

**TL;DR:** Always prefix every document, paper, README, issue card, and major section with `TL;DR`; surround bare URLs and filenames with spaces (never touching punctuation) and use plain ASCII math (zero raw LaTeX); onboard via root [`llms.txt`](../llms.txt) and the 2027 Systems Textbook (`10.5281/zenodo.25878093`); enforce `00 -> 120` 15-slot UNUM precedence, formal `LEXentr` (`100.00 -> 0.00`) grading with PR-SBOM custody, AST-verified Google-readability docstrings (`0` missing), O(n) scanner safety, stdlib-only portability, and `0`-violation silicon-family-only public hygiene.

Enforce, audit, and verify every skill edit, prompt rewrite, PR ticket bundle, and Python script across both portable skills (**`skills/lexifier/`** and **`skills/lex-pr-filer/`**) deterministically under the **LEX Laws of AI (00–120)** ([`lex_laws_00_120.txt`](./lexifier/references/lex_laws_00_120.txt)).

## Mandatory Execution Gates (Zero Exceptions)

0. **Invariant Laws — `TL;DR` Prefix, Space-Padded URLs/Filenames & Zero Raw LaTeX:** Every published paper, PDF, `README.md`, `SKILL.md`, GitHub issue card, PR ticket bundle, report, and major section MUST prefix with a crisp **`TL;DR`** before background, disclaimers, or deep detail; surround bare URLs and filenames/paths in CLI/plain-text output with clean spaces (` https://... ` and ` /path/to/file.pdf `, never touching punctuation); and use plain ASCII math (`->`, `>=`, `<=`, `x`, `!=` — zero raw LaTeX).
1. **Ordinal Precedence (`00 < 10 < ... < 120` + 2 Reserved UNUM Slots):** Lower numeric index strictly supersedes higher index; enforce commission-and-omission symmetry and halt on the first violated subsection with `[CONFLICT: Law XX.YY]`.
2. **Formal `LEXentr` (`100.00 -> 0.00`), NIST SP 2400-102 & Cadastral BOM / PR-SBOM Custody:** Grade every prompt defect on the FIRST CVSS v3.1 `10x` curve (spotting `PI:H` unquarantined prompt-injection slots and compaction-ratio drift `CR`), map defects to UNUM law slots + `NISTAML.061–067`, and attach a SHA3-512 `CycloneDX-LEX-CodeDeed` SBOM (`--sbom-out`) to every upstream PR bundle.
3. **Code Quality, O(n) Safety & Docstring Gate (AST-Verified):** Give every new or modified class, method, function, and test a concise docstring; keep scanners strictly linear O(n) (skipping `>256 KB`, `.min.js`, and `.bundle.js` to avoid backtracking DoS); verify `0` missing docstrings via `ast.parse()` and run `pytest` before every commit.
4. **Fail-Closed Agency, Pre-Flight Repo QA & Hyperscaler-First Framing (Laws 50, 80, 90):** Never weaken governing constraints, never drop template placeholders (`{var}`, `{{var}}`, `<<ANCHOR>>`, `${var}`) or literal parser labels (`FINAL ANSWER:`, `SOURCES:`, XML tags), default to dry-run (`--apply` / `--write-bundle` only on explicit authorization), author upstream PR code diffs strictly with frontier reasoning models (`git apply --check`), run Step 0 pre-flight scans across `.github/workflows/` (blocking auto-sync/external-PR guard repos to Issue-only) and `tests/` (flagging prompt snapshots & contract tests referencing the target file), lead upstream PR/issue pitches with **hyperscaler frontier dense & MoE token + determinism gains** (citing local bare-metal runs strictly as controlled physics/wattmeter simulations), and hold back any non-energy-saving rewrite honestly (`Law 90.92`).
5. **Standalone Portability:** Every skill under `skills/` must run on Python 3.10+ standard library only (zero repo-only imports) and bundle its own `SKILL.md`, `scripts/`, and `references/`.
6. **Public Hygiene & Silicon-Family-Only Gate:** Run `audit_public_hygiene.py` (`0` violations) and `gitleaks` before any commit; never embed usernames, private IPs, hostnames, credentials, personal OS paths, or exact hardware SKUs (use silicon-family labels only).
