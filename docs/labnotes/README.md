<!--
Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
-->

# LEX Prompting — Public Bare-Metal Lab Notes

**TL;DR:** Timestamped, silicon-family-anonymized bare-metal empirical soak logs and upstream field-feedback post-mortems reporting both verified wins and `Law 90.92` Truth-in-Code holdbacks/failures verbatim.

## Published Lab Notes

| Date | Study ID | Samples (NVML) | Highlights | Formats |
| :--- | :--- | ---: | :--- | :--- |
| `2026-12-28/29` | `STUDY-20261227-SOAK2` + `STUDY-20261229-SOAK4` | `27,151` (`14,416` NVML) + `144` Accuracy · `34` Filings (`1` Ext. PR) | **V3 + V4 Unified Lab Report (`13,590` V4 clean-cohort native-Ollama trials across `127` repos + `13,561` preserved V3 baseline):** V4 `prefill_only` **`-68.2%` NVML prefill J** (`96.1%` repo wins, `p=3.8e-22`), cache-busted `cold` **`-28.9%` J / `-40.2%` `J/out_tok`** at `-2.8%` `eval_tokens` (`88.9%` wins, `p=6.6e-15`; Dense `31b` **`-39.8%` J**), causal regression `R^2=0.7286` (`+108.0 J/1k tok`, `p=2.7e-32`), `warm_prefix` KV-cache parity (`p=0.764`), programmatic accuracy **`+16.7 pp`** on MoE `26b` (`-46.9%` J), + **Part III Field Triage Log** (`crewAI#11713` external PR with tests, `mistral-vibe#2081` assigned, `8` active pickups) | [Markdown](./2026-12-28_10k_overnight_multi_silicon_soak.md) · [Palimpsest PDF](./2026-12-28_10k_overnight_multi_silicon_soak_palimpsest.pdf) |

> **Scope & Independence Disclaimer:** Standalone personal independent engineering research (`is_legal_framework = False`); not a vendor benchmark and not endorsed by any employer. All hardware identifiers are strictly Silicon-Family-Only.
