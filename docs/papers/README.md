<!--
Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
-->

# LEX Prompting — Public Papers & Monographs

**TL;DR:** Canonical Zenodo DOI index, Markdown supplements, and offline reproducible PDF builders for the *LEX Prompting* & *AI Guardianship* research series.

## Canonical Publications & Reproducible Builders

| Paper | Title | Zenodo DOI | Reproducible Source in This Repo |
| :--- | :--- | :---: | :--- |
| **Teaching Paper (Pub/Sub)** | *The Poet's Guide to High-Entropy Prompt Engineering: Syntagmatic Adjacency Invariance, Signal-Density Compaction, Bare-Metal Energy Economics, and Publish/Subscribe Governance Across 1,035 Production AI Prompts* | [`10.5281/zenodo.25726812`](https://doi.org/10.5281/zenodo.25726812) | [21-Page PDF](./LEX_Teaching_Paper_21pp_Zenodo_25726812.pdf) · [212-Page Complete Textbook Upgrade](./LEX_Teaching_Paper_PubSub_20261228_CERN_Zenodo.pdf) · [`scripts/build_lex_teaching_paper_pdf.py`](../../scripts/build_lex_teaching_paper_pdf.py) · [`assets/templates/lex_teaching_paper/`](../../assets/templates/lex_teaching_paper/) |
| **Paper III Supplement** | *AI Guardianship: A Declaration of Human Agency — Ranked Ethical Laws (00–120) and 7-Human MPA* | [`10.5281/zenodo.25612406`](https://doi.org/10.5281/zenodo.25612406) | [9-Page CERN Zenodo PDF](./AI_Guardianship_A_Declaration_of_Human_Agency_LEX_Paper.pdf) · [`docs/AI_Guardianship_Declaration_of_Human_Agency_Supplement.md`](../AI_Guardianship_Declaration_of_Human_Agency_Supplement.md) · [`scripts/build_declaration_of_human_agency_pdf.py`](../../scripts/build_declaration_of_human_agency_pdf.py) |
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
