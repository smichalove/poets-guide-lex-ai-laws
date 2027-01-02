<!--
Copyright (c) 2026–2027 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
-->

# LEX Prompting — Public Bare-Metal Lab Notes & Teaching Reports

**TL;DR:** Timestamped, silicon-family-anonymized bare-metal empirical soak logs, committee-grade Red/Yellow/Green teaching dashboards, LEX Defect Severity Score (`10 -> 0` / `LEXentr`) rubrics, and upstream field-feedback post-mortems reporting both verified wins and `Law 90.92` Truth-in-Code holdbacks verbatim.

## Published Lab Notes

| Date | Study ID | Samples (NVML) | Highlights | Formats |
| :--- | :--- | ---: | :--- | :--- |
| `2027-01-01` (`2026-12-28/29` Soak) | `STUDY-20261227-SOAK2` + `STUDY-20261229-SOAK4` | `27,151` (`14,416` NVML) + `144` Accuracy · `34` Filings (`1` Merged PR · `1` Ext. PR) | **21-Page LEX Prompting Teaching Guide & Empirical Lab Report (`Modules 1–8` + Beginner Primer + FAQ + `Target-Based Scorecards` + Appendix B Financial Economics + Appendix C References & Genealogy, `9` Infographics incl. Engineer & MBA Financial Briefs):** Includes Author's Note, plain-English primer & Code Deed definition, color-coded inline teaching notes, visual TL;DR Infographic, V4 `prefill_only` **`-68.2%` NVML prefill J** (`p=3.8e-22`), cache-busted `cold` **`-28.9%` J / `-40.2%` `J/out_tok`** (`p=6.6e-15`; Dense `31b` **`-39.8%` J**), causal regression `R^2=0.7286` (`+108.0 J/1k tok`), `warm_prefix` KV-cache parity (`p=0.764`), programmatic accuracy **`+16.7 pp`** on MoE `26b` (`-46.9%` J), **LEX Defect Severity Score (`10 -> 0`) Rubric**, **7-Hypothesis Refutation Ledger**, **Appendix B `tokens/$` & Attenuated Cloud-to-Silicon Exchange Rate** ([Standalone Guide](../FINANCIAL_METHODOLOGY_AND_EXCHANGE_RATE.md) · [MBA Brief](./figures/fig8_financial_executive_mba_brief.png) · [Engineer View](./figures/fig7_financial_methodology_exchange_rate.png)), **Field Triage Log** (**`avibe#6868` MERGED**, `crewAI#11713` external PR), and **4 Hands-On Labs** | [CERN Zenodo `10.5281/zenodo.25878091`](https://doi.org/10.5281/zenodo.25878091) · [Academia.edu](https://www.academia.edu/185373271/LEX_Prompting_Teaching_Guide_and_Empirical_Lab_Report_27_151_Multi_Silicon_Bare_Metal_Trials_Matched_Three_Regime_NVML_Wattmeter_Physics_and_Programmatic_Accuracy) · [Markdown](./2026-12-28_10k_overnight_multi_silicon_soak.md) · [Teaching PDF (Google Drive)](https://drive.google.com/file/d/1h6RyZXpnzlfKtFwlK2-S0VdNUPy4hYlT/view?usp=sharing) · [Zenodo PDF Reader](https://zenodo.org/records/25878091/preview/LEX_Lab_Notes_2027.pdf) · [Figures](./figures/) |

> **Scope & Independence Disclaimer:** Standalone personal independent engineering research (`is_legal_framework = False`); not a vendor benchmark and not endorsed by any employer. All hardware identifiers are strictly Silicon-Family-Only.
