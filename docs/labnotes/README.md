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
| `2026-12-28/29` | `STUDY-20261227-SOAK2` + `SOAK1/2-UPSTREAM` | `13,561` (`3,666` NVML) · `34` Filings (`31` Open) | **`107/107` Code Deeds soaked + Live Upstream Soaks 1 & 2**: hyperscaler-first `-61.4%` input tokens & tighter determinism backed by controlled bare-metal simulation (`-25.6%` latency, `-12.8%` pooled / `-77.5%` peak CUDA J; `1,600x–8,887x` eROI; `98.81%` `gemma4` pass); **`31` live open PRs/Issues across `31` repos** including **Soak 1 Academic Waves 1 & 2** (`nasa/fprime#6716`, `stanfordnlp/dspy#11318` `247` tests, `Future-House/paper-qa#1394`, `snap-stanford/Biomni#401`, `huggingface/smolagents#3646`, `microsoft/RD-Agent#1636`) and **Soak 2 Hybrid** (`allenai/ai2-scholarqa-lib#74`, `pydantic/pydantic-ai#20861`, `crewAIInc/crewAI#11708`, `camel-ai/camel#4690`, `browser-use/browser-use#6889`), plus NIST SP 2400-102 & Zenodo `10.5281/zenodo.25726812` | [Markdown](./2026-12-28_10k_overnight_multi_silicon_soak.md) · [Palimpsest PDF](./2026-12-28_10k_overnight_multi_silicon_soak_palimpsest.pdf) |

> **Scope & Independence Disclaimer:** Standalone personal independent engineering research (`is_legal_framework = False`); not a vendor benchmark and not endorsed by any employer. All hardware identifiers are strictly Silicon-Family-Only.
