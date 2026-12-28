<!--
Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
-->

# Public Pull Request Prep Draft: `research` -> `main` (`poets-guide-lex-ai-laws`)

**TL;DR:** Law `80.81` draft-only Public PR package preparing `research -> main` (`https://github.com/smichalove/poets-guide-lex-ai-laws/compare/main...research`) with portable **`skills/lexifier/`**, formal CVSS v3.1 `10x` **`LEXentr` (`100.00 -> 0.00`)**, SHA3-512 **Cadastral Code-Deed BOM / `CycloneDX-LEX-CodeDeed` PR-SBOM**, `@lex_guardrail` AAA middleware, PostgreSQL `lex_telemetry` schema, `50` offline passing tests, and `3,141`-run silicon-family-only energy validation (`-15.9%` to `-77.5%` GPU Joules, `98.66%` pass rate). **NOT OPENED LIVE** pending explicit human `git ls-files` sign-off (`AGENTS.md` §3).

---

## 1. Proposed PR Metadata

**TL;DR:** Ready-to-paste title, target branch, and comparison URL for `gh pr create --base main --head research` after auth refresh and `git ls-files` approval.

- **Base Branch:** `main`
- **Head Branch:** `research`
- **Compare URL (after `git push origin research`):** `https://github.com/smichalove/poets-guide-lex-ai-laws/compare/main...research`
- **Proposed PR Title:** `Add LEXifier portable skill, formal LEXentr (100->0) Cadastral BOM/PR-SBOM, @lex_guardrail, and 3,141-run silicon energy harness`

---

## 2. Proposed Public PR Body (Copy-Paste Ready)

```markdown
## TL;DR

Promotes the verified `research` release into `main`, adding:
1. **Standalone Portable `skills/lexifier/` (Python 3.10+ stdlib-only):** Multi-surface prompt discovery across Python AST, O(n) TypeScript/JS REPL template literals (skipping `>256 KB` / `.min.js` / `.bundle.js`), and `.claude/` (`SKILL.md`, `commands/*.md`, `agents/*.md`), fail-closed placeholder & parser-anchor custody, natural Token `1–30` front-loading, and `--sbom-out` PR-SBOM export.
2. **Formal `LEXentr` (`100.00 -> 0.00`) & Cadastral Code-Deed BOM (`src/lex_bench/cadastral_bom.py`):** Exact FIRST CVSS v3.1 concave saturation curve scaled `10x` (`CRITICAL >=90` -> `HIGH 70–89.99` -> `MEDIUM 40–69.99` -> `LOW 0.01–39.99` -> `NONE 0.00`), mapped to the 15-slot UNUM LEX ordinal lattice (`00–120` + 2 reserved protocol slots), spotting unquarantined prompt-injection surfaces (`PI:H -> PI:Q`, Laws `30.31` & `100.101`) and compaction-ratio drift (`CR`, Law `90.91`), with SHA3-512 `CycloneDX-LEX-CodeDeed` PR-SBOM export.
3. **Runtime Guardrail & Telemetry Infrastructure (`guardrail_decorator.py`, `storage/telemetry_db.py`, `scripts/run_v3_fabric_soak_daemon.py`):** `@lex_guardrail` biological-vs-synthetic AAA middleware, `lex_telemetry` PostgreSQL schema with `canonical_studies` SHA3-512 ordinal roots, and restartable JSON-drain-aware multi-silicon soak harness.
4. **3,141-Run Bare-Metal Silicon Validation (Silicon-Family-Only):** Across `3,141` bare-metal runs (`37` sealed Code Deeds, `98.66%` pass rate) spanning four anonymized silicon families (NVIDIA Blackwell-class GPU, 24 GB Pascal CUDA class, 16 GB datacenter CUDA class, Apple Silicon unified-memory class), LEX Layer-1 compaction achieved **`-15.9%` to `-77.5%` GPU Joules** (`Wilcoxon p = 0.00195`, up to **`280.75 kWh / 1M calls`** saved at `1.3` PUE).
5. **Updated Governance & Documentation:** Top `TL;DR` prefix law enforced across `README.md`, `AGENTS.md`, `skills/README.md`, `skills/AGENTS.md`, and `skills/lexifier/SKILL.md`.

## Verification Gates (100% Pass, Zero Violations)

- `pytest -v`: **50 / 50 passed** (offline, zero cloud keys)
- `lex-bench seal --pack cso_packs/lex_laws_scenarios_26 --verify-only`: **VERIFIED** (`merkle_root=12d71ad1f73c5602be1de9ffe9bfafe3429512636d2ce9dd84138c0e698ea813`)
- `python scripts/audit_public_hygiene.py`: **PASS (0 violations)**
- `gitleaks detect --source=. --no-banner`: **PASS (0 leaks)**
- AST Docstring Gate: **0 missing docstrings** across `src/`, `skills/`, `tests/`

## AGENTS.md — Physical Energy Imperative (`Law 120`)

- Treat hot-path prompt bloat (`> 400` words, `< 35%` KV headroom) as a measurable silicon-energy and latency defect quantified in `J/call`, `kWh / 1M calls` (PUE `1.2–1.5`), and billed `Mtok / 1M calls`.
- Enforce natural Token `1–30` imperative front-loading, `DATA_ONLY` prompt-injection quarantine, and deterministic code-gate hoisting (`Arm D`) with zero behavioral drift.
```

---

## 3. Mandatory Human `git ls-files` Scope Decision (`AGENTS.md` §3)

**TL;DR:** Before merging `research -> main`, decide whether `main` should ship the full `research` snapshot OR a lean library-and-skills cut excluding draft sweep/ticket docs.

- **Option A — Full `research` Merge (All Tracked Files):** Merges core library (`src/lex_bench/`), portable `skills/lexifier/`, `tests/` (`50` tests), updated `README.md` / `AGENTS.md`, AND `docs/` audit reports + 5 staged PR soak bundles (`docs/pr_soak_bundles_20261227/`). Every file passes `audit_public_hygiene.py` (`0` violations) and `gitleaks` (`0` leaks), silicon-family-only.
- **Option B — Lean Public Release Branch (Library + Skill + Docs Only):** Cherry-pick core `src/`, `skills/`, `tests/`, `README.md`, `AGENTS.md`, `pyproject.toml`, and `scripts/lexify.py` + `scripts/init_lex_telemetry_db.py` while keeping draft upstream soak reports (`docs/DRYRUN_P0_ANTHROPIC_CVE_20261227.md`, `docs/WILD_GITHUB_25REPO_LEX_SWEEP.md`, `docs/pr_soak_bundles_20261227/`, `scripts/build_lex_teaching_paper_pdf.py`) exclusively on `research`.

---

## 4. Exact Execution Commands (Run Only After Human Approval)

```bash
# 1. Push latest signed research commits to GitHub (after refreshing gh auth or SSH key)
git push origin research

# 2. Open the Public PR for review on GitHub (Law 80.81 gate: run only when approved)
gh pr create \
  --repo smichalove/poets-guide-lex-ai-laws \
  --base main \
  --head research \
  --title "Add LEXifier portable skill, formal LEXentr (100->0) Cadastral BOM/PR-SBOM, @lex_guardrail, and 3,141-run silicon energy harness" \
  --body-file docs/PUBLIC_PR_RESEARCH_TO_MAIN_DRAFT.md
```
