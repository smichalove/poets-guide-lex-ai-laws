<!--
Copyright (c) 2026–2027 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
-->

# LEX Prompting — Public Papers & Monographs

**TL;DR:** Canonical Zenodo DOI index, Markdown supplements, and offline reproducible PDF builders for the *LEX Prompting* & *AI Guardianship* research series.

## Canonical Publications & Reproducible Builders

| Paper | Title | Zenodo DOI | Reproducible Source in This Repo |
| :--- | :--- | :---: | :--- |
| **Systems Textbook (2027 Complete Edition)** | *Finding the Signal in the Weights: A Systems Textbook on LEX Prompting, Inference Thermodynamics, and Deterministic AI Governance* (`216` pp, Hakloud.art, `MIT`) | [`10.5281/zenodo.25878093`](https://doi.org/10.5281/zenodo.25878093) · [Academia.edu](https://www.academia.edu/185373039/Finding_the_Signal_in_the_Weights_A_Systems_Textbook_on_LEX_Prompting_Inference_Thermodynamics_and_Deterministic_AI_Governance_Complete_Edition_) | [216-Page Duplex Print Galley (Drive)](https://drive.google.com/file/d/1F_zYZ3fS0JzUnfkRfV5fNAfz0qyFSWK_/view?usp=sharing) · [Zenodo PDF Reader](https://zenodo.org/records/25878093/preview/LEX_Textbook_2027.pdf) · [Complete Single-Scroll Markdown](../textbook/Finding_the_Signal_in_the_Weights_Complete_Edition.md) · [`scripts/build_textbook_galley_pdf.py`](../../scripts/build_textbook_galley_pdf.py) |
| **Empirical Lab Report (2027)** | *LEX Prompting Teaching Guide & Empirical Lab Report: 27,151 Multi-Silicon Bare-Metal Trials, Matched Three-Regime NVML Wattmeter Physics, and Programmatic Accuracy* (`21` pp, `MIT`) | [`10.5281/zenodo.25878091`](https://doi.org/10.5281/zenodo.25878091) · [Academia.edu](https://www.academia.edu/185373271/LEX_Prompting_Teaching_Guide_and_Empirical_Lab_Report_27_151_Multi_Silicon_Bare_Metal_Trials_Matched_Three_Regime_NVML_Wattmeter_Physics_and_Programmatic_Accuracy) | [21-Page Lab Report PDF (Drive)](https://drive.google.com/file/d/1h6RyZXpnzlfKtFwlK2-S0VdNUPy4hYlT/view?usp=sharing) · [Zenodo PDF Reader](https://zenodo.org/records/25878091/preview/LEX_Lab_Notes_2027.pdf) · [Markdown](../labnotes/2026-12-28_10k_overnight_multi_silicon_soak.md) · [`scripts/build_labnotes_palimpsest_pdf.py`](../../scripts/build_labnotes_palimpsest_pdf.py) |
| **Teaching Paper (Pub/Sub)** | *The Poet's Guide to High-Entropy Prompt Engineering: Syntagmatic Adjacency Invariance, Signal-Density Compaction, Bare-Metal Energy Economics, and Publish/Subscribe Governance Across 1,035 Production AI Prompts* | [`10.5281/zenodo.25726812`](https://doi.org/10.5281/zenodo.25726812) · [Academia.edu](https://www.academia.edu/185100654/The_Poets_Guide_to_High_Entropy_Prompt_Engineering_Syntagmatic_Adjacency_Invariance_Signal_Density_Compaction_Bare_Metal_Energy_Economics_and_Publish_Subscribe_Governance_Across_1_035_Production_AI_Prompts) | [21-Page PDF (Drive)](https://drive.google.com/file/d/1xwdMTPngdUIO5ubBzHdBkI4rOvul8roB/view?usp=sharing) · [Zenodo PDF Reader](https://zenodo.org/records/25726812/preview/01_LEX_Teaching_Paper_PubSub_CERN_Zenodo.pdf) · [216-Page Complete Textbook Upgrade (Drive)](https://drive.google.com/file/d/1mE6J9l58l4tBKZZstfOf7ZVMif-YPw5O/view?usp=sharing) · [Zenodo Textbook Reader](https://zenodo.org/records/25878093/preview/LEX_Textbook_2027.pdf) · [`scripts/build_lex_teaching_paper_pdf.py`](../../scripts/build_lex_teaching_paper_pdf.py) · [`assets/templates/lex_teaching_paper/`](../../assets/templates/lex_teaching_paper/) |
| **Paper III Supplement** | *AI Guardianship: A Declaration of Human Agency — Ranked Ethical Laws (00–120) and 7-Human MPA* | [`10.5281/zenodo.25612406`](https://doi.org/10.5281/zenodo.25612406) · [Academia.edu](https://www.academia.edu/184818553/AI_Guardianship_A_Declaration_of_Human_Agency_LEX_Paper) | [9-Page PDF (Drive)](https://drive.google.com/file/d/1v_vd7QxWMVN1troRY8eCTsEx7eSs1Via/view?usp=sharing) · [Zenodo PDF Reader](https://zenodo.org/records/25612406/preview/AI_Guardianship_A_Declaration_of_Human_Agency_LEX_Paper.pdf) · [`docs/AI_Guardianship_Declaration_of_Human_Agency_Supplement.md`](../AI_Guardianship_Declaration_of_Human_Agency_Supplement.md) · [`scripts/build_declaration_of_human_agency_pdf.py`](../../scripts/build_declaration_of_human_agency_pdf.py) |
| **Paper II** | *Escaping the Second-Order Blandness Trap: Avoiding Large Ordinal Defects in LEX Prompting* | *(Pending publication clearance)* | Empirical invariants encoded in [`src/lex_bench/`](../../src/lex_bench/) & [`skills/lexifier/`](../../skills/lexifier/) |
| **Paper I** | *The Poet's Guide to the Blandness Trap: Lexical Steering & Subspace Activation in Dense and Mixture-of-Experts (MoE) LLMs* | *(Pending publication clearance)* | Foundational `Token 1–30` Three-Pillar & `>=35%` KV headroom suite in [`src/lex_bench/`](../../src/lex_bench/) |

## Rebuilding PDFs Offline

```bash
# 21-page Teaching Paper PDF
python3 scripts/build_lex_teaching_paper_pdf.py

# AI Guardianship Declaration Supplement PDF
python3 scripts/build_declaration_of_human_agency_pdf.py
```

> **Scope & Independence Disclaimer:** Standalone personal independent engineering research (`is_legal_framework = False`); dual-licensed `MIT OR Apache-2.0` (manuscripts `CC-BY-4.0`).
