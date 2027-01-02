---
name: lex-pr-filer
license: MIT OR Apache-2.0
description: >-
  Assemble, verify, and hygiene-gate upstream Pull Request ticket bundles for
  LEX-compacted prompts under Laws 00-120: verifies 100% YAML frontmatter,
  placeholder, and parser-anchor custody, computes formal CVSS v3.1 10x LEXentr
  (100.00 -> 0.00) deltas, anonymizes bare-metal silicon-family witness tables,
  enforces Law 90.92 truth-in-code energy holdbacks, emits SHA3-512
  CycloneDX-LEX-CodeDeed PR-SBOMs, runs optional git apply --check, and stays
  strictly dry-run / local-bundle-only under Law 80.81 (zero automated live PRs).
---

<!--
Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
-->

# LEX PR Filer — Law-Governed Upstream PR Ticket Bundle & SBOM Packager

**TL;DR:** Run `python3 skills/lex-pr-filer/scripts/lex_pr_filer.py --repo owner/repo --file path/to/prompt.md --original orig.md --proposed lex.md --out-dir ./bundle` (Python 3.10+ stdlib-only, dry-run default) to verify placeholder/frontmatter/parser-anchor custody fail-closed, compute formal CVSS v3.1 `10x` **`LEXentr` (`100.00 -> 0.00`)** before/after scores, anonymize bare-metal silicon-family witness telemetry, enforce **Law `90.92`** energy holdbacks, scan output for zero PII/private leaks, and generate review-ready **`TICKET_BUNDLE.md`**, **`PR_SBOM_CycloneDX_LEX.json`**, **`proposed.patch`**, and **`proposed_patch_content.txt`** without ever filing a live GitHub PR automatically (`Law 80.81`).

Assemble repeatable, maintainer-friendly **"Teach, Learn, Care"** PR review packets for AI repositories (Python agents, TypeScript/JS REPLs, and `.claude/` skill/command files) governed by the **LEX Laws of AI (00–120)** ([`references/lex_laws_00_120.txt`](references/lex_laws_00_120.txt)) using the standalone Python 3.10+ stdlib CLI [`scripts/lex_pr_filer.py`](scripts/lex_pr_filer.py).

## Non-Negotiable Execution Rules

**TL;DR:** Prefix every bundle with `TL;DR`, lead every external issue/PR ticket card right up front with a Cloud Cost Invariant Estimate per `1M` tokens / `1M` calls (`0%` cold vs. `95%`-off cached), preserve direct quotes/metaphors strictly verbatim without unconfirmed embellishment, require frontier-authored rewrites, enforce `100%` custody + `Law 90.92` energy holdback + zero-PII public hygiene, and never run `gh pr create` without explicit human `Law 80.81` sign-off.

0. **Invariant Law — `TL;DR` Shall Always Prefix:** Every `TICKET_BUNDLE.md`, PR description, and index MUST begin with a crisp **`TL;DR`** stating exact word delta, `LEXentr` shift, custody status, and SBOM digest.
1. **Law `80.81` Human Sign-Off Gate (Zero Automated Filing):** Default mode is `--dry-run` (zero files written). Passing `--write-bundle` writes only local inspection files (`TICKET_BUNDLE.md`, `PR_SBOM_CycloneDX_LEX.json`, `proposed.patch`, `proposed_patch_content.txt`). Even `--print-gh-command` prints a copy-paste `gh pr create` command and NEVER executes network or GitHub mutations.
2. **Law `90.92` Truth-in-Code Energy Holdback:** When `--witness-json` reports measured bare-metal Joules where `lex_j >= ctrl_j` (no energy win), the bundler automatically sets `readiness = HOLD_BACK_NO_ENERGY_WIN` and refuses to mark the bundle `READY_TO_FILE` unless `--allow-positive-joules` is explicitly passed for diagnostic inspection.
3. **100% Fail-Closed Custody Verification:** Every `{var}`, `{{var}}`, `<<ANCHOR>>`, `${var}`, `$ARGUMENTS`, YAML frontmatter key, XML tag (`<tag>`), and literal parser label (`FINAL ANSWER:`, `SOURCES:`, `Thought:`, `Action:`, `Observation:`) present in `--original` MUST appear in `--proposed`; any dropped token or word inflation forces `NEEDS_POLISH`.
4. **Companion Reference Extraction (Zero Lost Docs):** When compacting long skill files (`> 1,000` words), pass `--companion-file` and `--companion-rel-path` to bundle a verbatim companion reference document into `proposed.patch` so Layer-1 stays `<= 400` words with zero lost reference material.
5. **Fail-Closed Public Hygiene & Silicon-Family Anonymization:** Every rendered artifact is scanned before emission to block private IPv4/CGNAT addresses, credentialed database DSNs, personal OS user paths, and corporate emails; witness node identifiers are strictly mapped to generic silicon-family labels.
6. **Optional Local `git apply --check` Verification:** Pass `--repo-checkout /path/to/clean/clone` to execute `git apply --check` against the exact target repository checkout before human review.
7. **Step 0 Upstream Repository Policy & Pre-Flight QA Gate (Fail-Closed Compliance):** Automatically audits `CONTRIBUTING.md`, `.github/PULL_REQUEST_TEMPLATE.md`, `.github/ISSUE_TEMPLATE/*`, `.github/workflows/*.yml`, `tests/` (or `test/`), `AGENTS.md`, `CLAUDE.md`, and `SECURITY.md` from `--repo-checkout` (or read-only via `--fetch-repo-policy` / `--policy-only`). Enforces four deterministic routing verdicts and surfaces pre-flight test/workflow traps before filing:
   - **Workflow Guard & Mirror Scan (`.github/workflows/`):** Automatically detects external-PR auto-closers (`close-external-prs.yml`) and read-only auto-sync mirror guards (`guard-skills.yml`, `.well-known/skills`, `auto-synced`) -> routes fail-closed to `BLOCK_NO_EXTERNAL_PRS` + `ISSUE_PROPOSAL.md`.
   - **Test & Snapshot Reference Scan (`tests/` / `test/`):** Automatically discovers unit tests and prompt snapshot fixtures referencing the target prompt filename/path (for example `test_harness_skill_guidance.py` or `rlm_python_interpreter_lm_request.json`) and lists them in `TICKET_BUNDLE.md`, `PR_BODY_NATIVE.md`, and `PR_SBOM_CycloneDX_LEX.json` so no PR misses required test updates.
   - `BLOCK_NO_EXTERNAL_PRS` (collaborator-only repos or CI workflow external-PR guards) -> blocks PR creation and emits `ISSUE_PROPOSAL.md` instead.
   - `HOLD_ISSUE_FIRST_REQUIRED` (repos requiring an accepted/assigned issue before PR) -> holds PR unless `--issue-ref #N` (or `--docs-only` when docs-exempt) is supplied, and emits `ISSUE_PROPOSAL.md`.
   - `HOLD_SECURITY_ADVISORY` (prompt-injection mitigation on a repo with private `SECURITY.md` disclosure) -> holds public PR pending private advisory review.
   - `READY_WITH_REPO_GATES` -> emits `PR_BODY_NATIVE.md` leading with **hyperscaler-hosted frontier dense & MoE token + determinism gains** (citing local bare-metal runs strictly as controlled physics/wattmeter simulations), preserving the upstream PR template verbatim, honoring concise human-native descriptions, and listing required DCO/CLA/SSH/lint/test checks.
8. **Mandatory Up-Front Cloud Cost Invariant Estimate per `1M` Tokens / `1M` Calls ("Teach, Learn, Care"):** Every future external repository GitHub issue (`ISSUE_PROPOSAL.md`) and PR ticket card (`TICKET_BUNDLE.md` / `PR_BODY_NATIVE.md`) MUST open right up front with a concrete **Cloud Cost Invariant Estimate per `1M` tokens / `1M` calls** anchored on `docs/FINANCIAL_METHODOLOGY_AND_EXCHANGE_RATE.md` as the primary FinOps business case for maintainers:
   - State the exact input tokens saved per call (`Delta_tok`) -> USD saved per `1M` calls (`USD_saved_1M(h) = Delta_tok * P_eff(h)`) across both **`0%` cold (`h = 0.0`)** and **`95%`-off cached (`h = 1.0`, `20x` attenuation, `P_eff(h) = P_in * (1 - 0.95 * h)`)** regimes alongside the explicit **`$/1M`-token unit basis**.
   - **Canonical `2026-12-30` Unit Basis:** `Gemini 4 Carbon` Standard Global `$4.00 / 1M` input (`$0.200 / 1M` `95%`-off cache read, `$20.00 / 1M` output) through Priority `$7.92 / 1M` input (`$0.396 / 1M` cache read); `Gemini Titanium` Global `$6.00 / 1M` through Priority Non-Global ceiling `$11.88 / 1M` input (`$0.594 / 1M` cache read, `$59.40 / 1M` output). Reference benchmark (`clean_181`, `917.39` GemBPE tok/call cut): `$3,669.55–$10,898.55 / 1M` calls cold -> `$183.48–$544.93 / 1M` calls at `100%` `95%`-off cache hit.
9. **Verbatim Custody of Direct Quotes & Metaphors (Zero Unconfirmed Embellishment):** Never embellish, pad, paraphrase, or restate the user's or author's direct quotes, metaphors, epigraphs, or spoken lines in any PR, issue, doc, or skill artifact without explicit positive confirmation; preserve exact wording verbatim or fail closed until confirmed.

## Quick Execution

**TL;DR:** Dry-run audit by default; pass `--write-bundle` to emit the local inspection folder, `--witness-json` for bare-metal telemetry, and `--print-gh-command` to display the post-review `gh` CLI command.

```bash
# 1. Dry-run custody + LEXentr + hygiene audit (writes zero files)
python3 skills/lex-pr-filer/scripts/lex_pr_filer.py \
  --repo owner/example-ai-repo \
  --file .claude/commands/triage.md \
  --original ./orig_triage.md \
  --proposed ./lex_triage.md \
  --out-dir ./pr_bundle_out

# 2. Write complete local PR review bundle + verify patch against a local clone
python3 skills/lex-pr-filer/scripts/lex_pr_filer.py \
  --repo owner/example-ai-repo \
  --file .claude/commands/triage.md \
  --original ./orig_triage.md \
  --proposed ./lex_triage.md \
  --out-dir ./pr_bundle_out \
  --slot S0 \
  --severity P0 \
  --witness-json ./witness_runs.json \
  --repo-checkout /path/to/example-ai-repo \
  --write-bundle \
  --print-gh-command

# 3. Bundle a long skill rewrite alongside an extracted companion reference file
python3 skills/lex-pr-filer/scripts/lex_pr_filer.py \
  --repo owner/plugins-repo \
  --file skills/legal/SKILL.md \
  --original ./orig_skill.md \
  --proposed ./lex_skill.md \
  --companion-file ./companion_guide.md \
  --companion-rel-path skills/legal/references/template-guide.md \
  --out-dir ./pr_bundle_s0 \
  --write-bundle

# 4. Step 0 policy-only preflight audit against an upstream repo (read-only via gh api)
python3 skills/lex-pr-filer/scripts/lex_pr_filer.py \
  --policy-only \
  --repo owner/example-ai-repo \
  --fetch-repo-policy \
  --json
```

## Witness Telemetry JSON Schema (`--witness-json`)

**TL;DR:** Pass a JSON array of anonymized silicon-family witness rows (no hostnames or private IPs required).

```json
[
  {
    "silicon_class": "32 GB Datacenter CUDA Class (HBM2)",
    "model": "gemma4:31b",
    "arch": "Dense",
    "runs": 20,
    "ctrl_ms": 5097.9,
    "lex_ms": 2276.6,
    "ctrl_j": 1018.68,
    "lex_j": 415.5,
    "wilcoxon_p": 0.00195
  }
]
```

## Generated Bundle Artifacts (`--write-bundle`)

- `TICKET_BUNDLE.md` — `TL;DR`-prefixed internal inspection report with Step 0 Repo Policy Gate, `LEXentr` table, 15-slot UNUM mapping, anonymized witness table, and unified diff.
- `PR_BODY_NATIVE.md` — Concise, maintainer-native PR description preserving the target repo's `.github/PULL_REQUEST_TEMPLATE.md` verbatim (default target of `--print-gh-command`).
- `ISSUE_PROPOSAL.md` — Emitted automatically whenever Step 0 detects `HOLD_ISSUE_FIRST_REQUIRED` or `BLOCK_NO_EXTERNAL_PRS` (with `--print-gh-command` routing to `gh issue create`).
- `PR_SBOM_CycloneDX_LEX.json` — Machine-verifiable `CycloneDX-LEX-CodeDeed` PR-SBOM sealed with `SHA3-512` original, compacted, patch, and composite BOM digests.
- `proposed.patch` — Clean unified diff (`a/<file>` -> `b/<file>`, plus optional companion file creation diff).
- `proposed_patch_content.txt` — Complete drop-in proposed file text.
