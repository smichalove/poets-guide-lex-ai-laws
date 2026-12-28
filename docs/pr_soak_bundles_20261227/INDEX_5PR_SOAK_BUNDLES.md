<!--
Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
-->

# 5-PR Frontier Soak Ticket Bundles — Inspection Index (`2026-12-27`)

**TL;DR:** Full **3,141-run bare-metal soak batch COMPLETED** across `37` Code Deeds and `7` silicon nodes (`98.66%` pass rate, zero Emporia storm trips). Five frontier-authored, `git apply --check`-verified PR ticket bundles (each with anonymized Silicon-Family topology, formal `LEXentr` `100.00 -> 0.00` grading, `CycloneDX-LEX-CodeDeed` PR-SBOM, and `## AGENTS.md` Law 120 block) are staged below for your **per-ticket Law `80.81` inspection**. Sealed 5-PR Cadastral Ledger Root (`SHA3-512`): `d237455389328ada6f2169f58423424b...`.

---

## 1. 5-PR Soak Inspection Matrix (760 Bare-Metal Witness Runs)

| PR # | `defect_id` | Tier | Repository (`HEAD`) | Words (`Before -> After`) | `LEXentr` (`100->0`) | Witness Runs | Peak CUDA Energy Win (`PUE 1.3`) | Readiness | Bundle |
| :-: | :-: | :---: | :--- | :---: | :---: | ---: | :---: | :---: | :--- |
| **#01** | `#59` | `P0-Anthropic-REPL` | `anthropics/claude-code` (`83819c4`) | `819 -> 351` (-57.1%) | **`67.94 -> 56.54`** (`MEDIUM`) | 80 | **`-59.21%` J (`217.81 kWh/1M`, `p=0.00195`)** | `NEEDS_POLISH` | `PR_01_anthropics_claude-code/TICKET_BUNDLE.md` |
| **#02** | `#62` | `P0-Anthropic-Skill` | `anthropics/knowledge-work-plugins` (`cda82fc`) | `2042 -> 361` (-82.3%) | **`98.80 -> 56.54`** (`MEDIUM`) | 220 | **`-19.23%` J (`82.1 kWh/1M`, `p=0.00195`)** | `NEEDS_POLISH` | `PR_02_anthropics_knowledge-work-plugins/TICKET_BUNDLE.md` |
| **#03** | `#64` | `P0-Anthropic-Skill` | `anthropics/financial-services` (`18162e3`) | `2224 -> 464` (-79.1%) | **`83.07 -> 69.07`** (`MEDIUM`) | 100 | **`-16.39%` J (`70.3 kWh/1M`, `p=0.23242`)** | `NEEDS_POLISH` | `PR_03_anthropics_financial-services/TICKET_BUNDLE.md` |
| **#04** | `#51` | `T0-Ukraine-Medical` | `knowledge-ukraine/medlocalgpt` (`14efc95`) | `184 -> 83` (-54.9%) | **`61.33 -> 0.00`** (`NONE`) | 180 | **`-77.46%` J (`280.75 kWh/1M`, `p=0.00195`)** | `READY_TO_FILE` | `PR_04_knowledge-ukraine_medlocalgpt/TICKET_BUNDLE.md` |
| **#05** | `#3` | `P1-CVE-Ecosystem` | `langchain-ai/langchain` (`fa7da1c`) | `998 -> 147` (-85.3%) | **`97.25 -> 62.07`** (`MEDIUM`) | 180 | **`-67.37%` J (`240.29 kWh/1M`, `p=0.00195`)** | `NEEDS_POLISH` | `PR_05_langchain-ai_langchain/TICKET_BUNDLE.md` |

---

## 2. Why `langflow`, `litellm`, and `autogen` Were Held Back (Law `90.92` Truth-in-Code)

- During the `3,141`-run bare-metal NVML soak, the automated `12B` drafts for `#65` (`langflow-ai/langflow`, `+6.3%` J), `#66` (`BerriAI/litellm`, `+4.5%` J), and `#69` (`microsoft/autogen`, `+1.4%` J) triggered slightly longer decode outputs and did not save bare-metal Joules.
- Per **Law `90.92` (No Alignment Faking)**, those three were held out of this 5-PR soak wave rather than shipping unverified energy claims; they can be frontier-rewritten and re-soaked in Wave 2 before any PR.

## 3. Approval Protocol (`Law 80.81`)

Inspect each `PR_0X_*/TICKET_BUNDLE.md`, `patch.diff`, and `code_deed_sbom.json`. Reply with the approved PR numbers (e.g., `approve PR 01 02 03 04 05`) to execute live forks and `gh pr create`.
