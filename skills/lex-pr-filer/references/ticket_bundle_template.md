<!--
Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
-->

# [__SLOT__] Frontier PR Ticket Bundle — `__REPO__`
Severity: __SEVERITY__
Type: __PR_TYPE__

**TL;DR:** Frontier-authored, zero-regression LEX Code-Deed PR bundle for **`__REPO__`** targeting [`__FILE_PATH__#L__LINE_START__`](__BLOB_URL__). Cuts Layer-1 prompt length **`__WORDS_BEFORE__ -> __WORDS_AFTER__` words (`__WORD_DELTA_PCT__`)**, shifts formal CVSS v3.1 `10x` **`LEXentr` from `__LEXENTR_BEFORE__` (`__BAND_BEFORE__`) -> `__LEXENTR_AFTER__` (`__BAND_AFTER__`)**, verifies `100%` placeholder / YAML frontmatter / parser-anchor custody (`readiness = __READINESS__`), and attaches a `SHA3-512` `CycloneDX-LEX-CodeDeed` PR-SBOM (`__BOM_SHORT__...`). **STATUS: LOCAL REVIEW PACKET (`Law 80.81` — zero live GitHub PR opened).**

---

## 1. Repository, Ownership & Pull Request Header
- **Severity / Type:** `__SEVERITY__` | `__PR_TYPE__`
- **Repository URL:** [__REPO_URL__](__REPO_URL__) (`default_branch`: `__DEFAULT_BRANCH__` | `head_sha`: `__HEAD_SHA__` | `license`: `__LICENSE_ID__`)
- **Target File Blob URL:** [__BLOB_URL__](__BLOB_URL__) (`symbol`: `__SYMBOL__`, `line`: `__LINE_START__`)
- **Repository Owner:** __OWNER_NAME__
- **Proposed PR Title:** `__PR_TITLE__`
- **Custody & Patch Gate:** `readiness = __READINESS__` | `warnings = __WARNINGS__` | `git apply --check`: `__GIT_APPLY_STATUS__`
__COMPANION_BULLET__

### Step 0: Upstream Repository Policy Gate
__REPO_POLICY_SECTION__

---

## 2. Formal `LEXentr` (`100.00 -> 0.00`) Grading & 15-Slot UNUM Law Mapping

| Metric | Before (Upstream) | After (Frontier LEX) | Delta |
| :--- | :---: | :---: | :---: |
| **`LEXentr` Score (`100.00 -> 0.00`, CVSS v3.1 `10x`)** | **`__LEXENTR_BEFORE__` (`__BAND_BEFORE__`)** | **`__LEXENTR_AFTER__` (`__BAND_AFTER__`)** | **`__LEXENTR_DELTA__`** |
| **Words / Est. Tokens** | `__WORDS_BEFORE__` w / `__TOKENS_BEFORE__` tok | `__WORDS_AFTER__` w / `__TOKENS_AFTER__` tok | **`__WORD_DELTA_PCT__`** (`retention=__RETENTION__`) |
| **Single-Tuple `P_30` Law Pass** | `__LAW_BEFORE__` | **`__LAW_AFTER__`** | __LAW_DELTA__ |
| **CVSS-Curve Vector** | `__VECTOR_BEFORE__` | `__VECTOR_AFTER__` | — |
| **UNUM LEX Law Slots Triggered** | `__SLOTS_BEFORE__` | `__SLOTS_AFTER__` | __SLOTS_DELTA__ |
| **Anti-Patterns Detected** | `__ANTIPATTERNS_BEFORE__` | `__ANTIPATTERNS_AFTER__` | — |
| **NIST SP 2400-102 (`NISTAML.061-067`)** | `__NIST_AML_BEFORE__` | `__NIST_AML_AFTER__` | __NIST_AML_DELTA__ |
| **Cadastral BOM `SHA3-512`** | `orig=__ORIG_SHA_SHORT__...` | `comp=__COMP_SHA_SHORT__...` | `bom=__BOM_SHORT__...` |

---

## 3. Hyperscaler Token Impact & Controlled Bare-Metal Simulation Telemetry (`PUE __PUE__`)

__WITNESS_SECTION__

---

## 4. Attached `CycloneDX-LEX-CodeDeed` PR-SBOM
Saved alongside this bundle at [`PR_SBOM_CycloneDX_LEX.json`](./PR_SBOM_CycloneDX_LEX.json) (`serialNumber: __SBOM_SERIAL__`, `patch_sha3_512: __PATCH_SHA_SHORT__...`).

---

## 5. Proposed Friendly "Teach, Learn, Care" PR Description

```markdown
### TL;DR
Compacts and hardens `__FILE_PATH__` (`__WORDS_BEFORE__ -> __WORDS_AFTER__` words, `__WORD_DELTA_PCT__`) to cut recurring prefill tokens, KV-cache footprint, and sampling variance on **hyperscaler-hosted frontier dense & sparse MoE models** while preserving `100%` of YAML frontmatter, template placeholders, XML delimiters, and output-parser anchors. Shifts formal `LEXentr` from `__LEXENTR_BEFORE__` (`__BAND_BEFORE__`) to `__LEXENTR_AFTER__` (`__BAND_AFTER__`) and attaches a verifiable `SHA3-512` `CycloneDX-LEX-CodeDeed` PR-SBOM.

### What Changed (Zero Behavioral Drift)
- Preserved every `{var}`, `{{var}}`, `<<ANCHOR>>`, `${var}`, `$ARGUMENTS`, YAML frontmatter key, and literal parser label verbatim.
- Front-loaded domain imperatives into Tokens `1-30` for tighter instruction determinism on large dense & MoE models, and quarantined untrusted input interpolation slots as `DATA_ONLY` (`Laws 30.31 & 100.101`).
- Kept hot-path Layer-1 instructions compact (`<= 400` words, `>= 35%` KV headroom) to slash billed cloud prefill tokens and verified physical GPU energy savings in controlled bare-metal wattmeter simulations.

## AGENTS.md
- **Hyperscaler Token & Physical Energy Imperative (Law 120):** Treat hot-path Layer-1 prompt bloat as a measurable cloud-token, output-determinism, and silicon-energy defect (quantified in billed `Mtok / 1M calls`, `J/call`, and `kWh / 1M calls` at `1.2-1.5` datacenter PUE), not a cosmetic nit.
- **Boundary Discipline (`<= 400` Words, `>= 35%` KV Headroom, `DATA_ONLY` Quarantine):** Front-load natural domain-native imperatives in Tokens `1-30`, quarantine all untrusted user/retrieved inputs strictly as `DATA_ONLY` (`Laws 30.31 & 100.101`), and preserve `100%` of YAML frontmatter, placeholders, and output-parser anchors.
```

---

## 6. Unified Diff Preview (`proposed.patch`)

```diff
__UNIFIED_DIFF__
```
