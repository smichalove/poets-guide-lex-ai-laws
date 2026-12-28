<!--
Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
-->

## Summary

**TL;DR:** Compacts `.claude/agents/ark-build-manager.md` from `2,316` words (`~3,080` prompt tokens) to `~450` words (`-80%` always-loaded prompt bloat) and extracts all verbatim CLI snippets, cluster-log recipes, local verification commands, and report/docs templates into `.claude/agents/references/ark-build-manager-playbook.md` (zero lost operational detail; 100% YAML frontmatter preserved verbatim).

- **Why:** `.claude/agents/ark-build-manager.md` is loaded into the system prompt on every agent invocation. Separating the concise decision/routing Layer-1 agent prompt from the on-demand Layer-2 command playbook reduces recurring input-token cost, preserves KV-cache headroom, and lowers inference latency/energy on both cloud and local models without changing workflow behavior.
- **What changed:**
  - Compacted `.claude/agents/ark-build-manager.md` while keeping YAML frontmatter (`name`, `description`, `tools`, `model`, `color`, `skills`), all 4 workflow steps, all 8 failure categories & skill delegates, transient rerun criteria, consolidated draft-PR strategy, and core principles intact.
  - Added `.claude/agents/references/ark-build-manager-playbook.md` holding every original `gh run`, Aikido, Chainsaw, Playwright, CLI, Go, Docker, `cluster-logs`, and `./docs` command verbatim.
- **Verification:** Verified with `git apply --check` against `main` (`4d168f0`), 100% YAML frontmatter & custody check via `skills/lex-pr-filer`, and paired `N=5` ABABAB local inference checks on Apple Silicon Unified-Memory Class (`gemma4:26b`, zero schema regressions).

## Checklist

- [x] Docs / agent prompt efficiency refactor (zero runtime code behavior change)
- [x] Follows the contributor guide and standards
- [x] Title uses conventional commit format (`docs(agents): ...`)
- [x] Commits are signed off (`git commit -s`)
- [x] No Go, Python, or TypeScript runtime code directories touched
- [x] AI assistance disclosed below

## AI assistance

Drafted and verified with AI assistance (Gemini + local open-weight `gemma4:26b` verification via `poets-guide-lex-ai-laws` `lex-pr-filer`), human-reviewed and tested before submission.

## AGENTS.md — Physical Energy Imperative (Law 120)

- Treat hot-path always-loaded agent prompt bloat (`> 400` words) as a measurable token, latency, and silicon-energy defect rather than a cosmetic nit.
- Keep Layer-1 agent prompts compact and front-loaded while extracting long command tables into on-demand reference playbooks so repeated agent turns preserve KV-cache headroom with zero behavioral drift.
