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
| `2026-12-28/29` | `STUDY-20261227-SOAK2` | `13,561` (`3,666` NVML) · `34` Filings (`0/10` PRs merged) | **Hostile-referee-hardened v2 report (`107/107` Code Deeds, `9,640` Apple UMA + `3,921` CUDA [`3,666` NVML + `255` non-NVML], `98.06%` CUDA / `98.81%` `gemma4` schema pass):** `-61.4%` mean input tokens, `-25.6%` latency (`-46.1%` SD), `-13.3%` all-NVML / **`-10.6%` clean `45`-deed NVML** (`-21.9%` SD; `13` outliers quarantined, `16` holdbacks disclosed, `eval_tokens` & prefix-caching limits explicit) + **Part II Field Triage Log** (`31` open across `31` repos, `7` initial triage/contributor responses) | [Markdown](./2026-12-28_10k_overnight_multi_silicon_soak.md) · [Palimpsest PDF](./2026-12-28_10k_overnight_multi_silicon_soak_palimpsest.pdf) |

> **Scope & Independence Disclaimer:** Standalone personal independent engineering research (`is_legal_framework = False`); not a vendor benchmark and not endorsed by any employer. All hardware identifiers are strictly Silicon-Family-Only.
