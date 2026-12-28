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
| `2026-12-28` | `STUDY-20261227-SOAK2` | `13,561` (`3,666` NVML) | **`107/107` Code Deeds soaked**: `-61.4%` input tokens, `-25.6%` latency, `-12.8%` pooled CUDA J (`42/58` NVML winners up to `-61.2%` pooled / `-77.5%` peak; `1.29–1.64 kWh` experiment cost vs. `2.6–14.5 MWh` OSS fleet savings -> `1,600x–8,887x` eROI; `98.81%` `gemma4` pass rate; live upstream field feedback on `avibe#6868` Codex `👍`, `amd/gaia#12062`, `google/adk-python#9035`, `stripe/ai#663`, NIST SP 2400-102, & Zenodo `10.5281/zenodo.25726812`) | [Markdown](./2026-12-28_10k_overnight_multi_silicon_soak.md) · [Palimpsest PDF](./2026-12-28_10k_overnight_multi_silicon_soak_palimpsest.pdf) |

> **Scope & Independence Disclaimer:** Standalone personal independent engineering research (`is_legal_framework = False`); not a vendor benchmark and not endorsed by any employer. All hardware identifiers are strictly Silicon-Family-Only.
