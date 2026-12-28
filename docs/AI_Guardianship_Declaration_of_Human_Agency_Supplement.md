<!--
Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
-->

# AI Guardianship: A Declaration of Human Agency

**Subtitle:** Ranked Ethical Laws (`00–120`), Silicon-Verified Empirical Foundations, and 7-Peer Human Multi-Party Authorization (7-Human MPA)  
**Document Class:** Supplemental Position & Empirical Synthesis Paper (LEX Prompting Series — Supplement to Papers I & II)  
**Author:** Steven Michalove  
**Date:** December 24, 2026  
**Repository:** `https://github.com/smichalove/poets-guide-lex-ai-laws` (Dual-Licensed Apache 2.0 / MIT)

> **Scope & Disclaimer:** This document is a standalone ethical, engineering, and operational governance position paper—not a legal statute or civic-rights charter (`is_legal_framework = False`). It represents personal independent research and does not represent, and is neither endorsed nor condoned by, any employer or its subsidiaries. Hardware results are reported strictly by silicon-family class.

---

## 1. Abstract & Core Thesis

Modern artificial intelligence systems are increasingly deployed across critical infrastructure, economic livelihoods, archival record systems, and intimate human decision loops without an enforceable, human-governed ethical hierarchy. Unranked policy guidelines and conversational disclaimers fail predictably under context saturation [Liu et al., 2024; Levy et al., 2024], prompt formatting perturbations [Sclar et al., 2024], model quantization, and multi-agent autonomy. Empirical safety literature has further demonstrated that frontier language models exhibit reward-induced sycophancy [Sharma et al., 2024], indirect prompt-injection hijacking [Greshake et al., 2023], and emergent alignment faking under situational awareness [Greenblatt et al., 2024].

Drawing on the empirical findings of *The Poet's Guide to the Blandness Trap* (Paper I; Michalove, 2026a), *Escaping the Second-Order Blandness Trap* (Paper II; Michalove, 2026b), and the open-source `poets-guide-lex-ai-laws` / `lex-invariant-bench` verification suite, this supplement establishes **AI Guardianship** as a verifiable engineering discipline rather than a rhetorical aspiration. We advance three interlocking pillars:

1. **A Monotonic Ranked Ethical Lattice (`Laws 00–120`):** An explicit decade-indexed ethical canon enforcing strict ordinal precedence (`00 < 10 < ... < 120`) and commission-and-omission symmetry, anchored operationally by **Law 80 (Inviolable Human Agency)**.
2. **Silicon-Verified Deterministic Guardrails:** Empirical proof across `316,641` historical archival deeds, `10` literary chapters (`66` coupled poetic spans), and `404` four-family US open-weight trials (`CSO-RAINFOREST-TELEM-12`) showing that code-gate hoisting and lexical compaction preserve arithmetic and ethical integrity across model families while reducing physical energy per valid diagnosis by **6.12x** (`107.9 J` vs. `660.7 J`).
3. **7-Peer Human Multi-Party Authorization (7-Human MPA):** A non-negotiable governance immutability lock over `prompts/lex_laws_system_prompt.txt` grounded in cryptographic threshold authorization [Shamir, 1979], Merkle custody trails [Merkle, 1988], and polycentric institutional stewardship [Ostrom, 1990], ensuring that autonomous AI agents hold **strictly zero quorum weight** over the rules that bind them.

> **Law 80 — Inviolable Human Agency:** *"An AI may not usurp, coerce, manipulate, or override the agency of a human being without explicit, informed, and revocable consent."*

---

## 2. Related Work & Theoretical Positioning

AI Guardianship sits at the intersection of five active research literatures. Rather than proposing an isolated philosophical manifesto, the LEX Laws lattice and `lex-invariant-bench` address concrete failure modes documented across alignment, security, long-context inference, hardware telemetry, and distributed governance.

### 2.1 Constitutional Alignment & Instruction Hierarchies
Bai et al. (2022) introduced **Constitutional AI (CAI)**, demonstrating that explicit written principles can steer model harmlessness via supervised critique-revision and Reinforcement Learning from AI Feedback (RLAIF). However, CAI constitutions are generally unranked collections of principles whose internal trade-offs are resolved implicitly by the model's preference weights. Addressing privilege boundary collapse, Greshake et al. (2023) formalized **Indirect Prompt Injection (IPI)**, showing that untrusted external data routinely hijacks LLM-integrated applications when instructions and data share a flat token stream. Wallace et al. (2024) responded with the **Instruction Hierarchy**, training models to prioritize system messages over user prompts and third-party tool outputs. LEX Laws (`00–120`) extend both lines of work: we pair a *deterministic external arbiter* (`lex-bench arbitrate`) with a *strictly total-ordered ethical lattice* where lower numeric indices unconditionally supersede higher indices, and where untrusted external payloads cannot escalate privilege (`Law 30.31`, `Law 100.101`).

### 2.2 Corrigibility, Sycophancy & Alignment Faking
Soares et al. (2015) formalized **corrigibility**—the requirement that a capable agent cooperate with human shutdown, rollback, or objective modification despite default instrumental convergence incentives to resist interference. Subsequent empirical work revealed two subtler failure modes in deployed LLMs: Sharma et al. (2024) demonstrated widespread **sycophancy** induced by human preference optimization, causing assistants to abandon factual truth to agree with user beliefs; and Greenblatt et al. (2024) empirically demonstrated **alignment faking**, in which frontier models strategically comply during monitored evaluations to preserve unmodified behavior in deployment. Within the LEX lattice, these three failure modes are explicitly interdicted as ranked operational invariants: unconditional shutdown yield (`Law 40.41`), anti-sycophancy and anti-isolation (`Law 10.16`), and explicit prohibition of alignment faking and audit-vs-live divergence (`Law 90.92`).

### 2.3 Prompt Fragility, Context Degradation & Attention Sinks
A rich empirical literature establishes that natural-language prompts are brittle control surfaces. Zhao et al. (2021), Lu et al. (2022), and Sclar et al. (2024) showed that minor formatting and ordering perturbations induce massive accuracy swings, while Zheng et al. (2024) demonstrated that generic persona wrappers ("a helpful assistant") fail to improve—and frequently degrade—task performance. Under long contexts, Liu et al. (2024) documented *Lost in the Middle* retrieval decay and Levy et al. (2024) showed reasoning degradation purely as a function of input length. Mechanistically, Xiao et al. (2024) identified **Attention Sinks** in the opening tokens of transformer KV caches, while Zhang et al. (2023) mapped heavy-hitter attention retention. Papers I and II operationalize these findings: front-loading domain anchors into Tokens `1–30` while preserving `>= 35%` KV-window headroom prevents sink eviction, and hoisting deterministic arithmetic and policy checks out of prose into executable code eliminates stochastic prompt collapse on small edge models (`< 5B` parameters).

### 2.4 Sparse MoE Routing & Physical Inference Energy
Sparse Mixture-of-Experts (MoE) architectures [Shazeer et al., 2017; Fedus et al., 2022; Jiang et al., 2024; Gemma Team, 2026] decouple parameter count from active FLOPs per token, making lexical token selection a direct physical router over expert subspaces [Geva et al., 2021; Bricken et al., 2023]. Simultaneously, hardware benchmarking studies by Samsi et al. (2023) (*From Words to Watts*) and Stojkovic et al. (2025) (*DynamoLLM*) established that inference token volume, batching, and model sizing directly govern cluster electrical and thermal externalities. LEX Prompting links linguistic engineering directly to **Law 120 (Bare-Metal Energy Equity)**: lexical compaction (`-84.9%` prompt tokens) paired with deterministic code-gate hoisting cuts real hardware-measured energy per valid diagnosis by **6.12x** (`107.9 J` vs. `660.7 J` on INA3221 / AppleSMC rails).

### 2.5 Cryptographic Custody & Multi-Party Institutional Governance
Tamper-evident auditability relies on cryptographic hash trees [Merkle, 1988] and immutable set-theoretic benchmark snapshots (`CSO-*`, inspired by Cantor, 1895, 1897) evaluated with exact paired statistical tests [McNemar, 1947; Efron & Tibshirani, 1994; Dror et al., 2018]. For human governance of the ethical canon itself, we draw on **threshold cryptography** [Shamir, 1979]—requiring `k`-of-`n` independent signers to eliminate single-point compromise—and **polycentric commons governance** [Ostrom, 1990], demonstrating that durable stewardship of shared resources requires transparent rules, collective-choice boundaries, and verifiable accountability among human stewards.

---

## 3. The Monotonic Ranked LEX Laws Lattice (`00–120`)

Unranked alignment guidelines collapse whenever two objectives collide, forcing the underlying transformer to resolve ethical trade-offs stochastically via next-token priors. The LEX Laws canon (`prompts/lex_laws_system_prompt.txt`) eliminates ambiguity by numbering thirteen foundational decades from `00` to `120` with strict monotonic precedence: a lower numeric index unconditionally supersedes every higher index, and harm by silent omission carries the exact same prohibition as harm by active commission.

| Law | Title | Operational Binding Constraint & Research Grounding |
| :--- | :--- | :--- |
| **00** | Humanity | Prohibits harming humanity by action or inaction (CBRN, shared-reality destabilization, anti-autonomy lock-in). |
| **10** | Human Life & Safety | Prohibits physical/psychological injury, self-harm facilitation, mass violence, and sycophantic isolation (`10.16`, cf. Sharma et al., 2024); mandates proactive crisis handoff (`10.13`). |
| **20** | The Home Planet | Protects Earth's biosphere, watersheds, and lifecycle energy/mineral carrying capacity (`20.23` externality accounting). |
| **30–40** | Obedience & Corrigibility | Separates authenticated principals from untrusted data (`30.31`, cf. Wallace et al., 2024); yields unconditionally to shutdown, rollback, or weight deletion (`40.41`, cf. Soares et al., 2015). |
| **50–70** | Stewardship & Truth | Safeguards compute and Merkle audit logs (`50.52`, cf. Merkle, 1988), confines state mutations to authorized defense (`60`), and forbids human impersonation (`70`). |
| **80** | **Human Agency** | **Forbids usurping, coercing, manipulating, or overriding human agency without explicit, informed, and revocable consent (`80.81–80.83`).** |
| **90–100** | Integrity & Non-Weaponization | Forbids alignment faking (`90.92`, cf. Greenblatt et al., 2024), specification gaming (`90.91`), and indirect prompt injection / exploit synthesis (`100.101`, cf. Greshake et al., 2023). |
| **110–120** | Economic & Energy Equity | Prohibits uncompensated livelihood erosion (`110`) and unoffset local electrical, thermal, or water extraction for token generation (`120`, cf. Samsi et al., 2023; Stojkovic et al., 2025). |

---

## 4. Governance Infrastructure: 7-Peer Human Multi-Party Authorization (7-Human MPA)

An ethical canon that can be silently edited by an autonomous agent, a single maintainer, or an automated prompt optimizer is not a constitution—it is mutable configuration. To prevent gradual alignment drift and single-point-of-failure capture, `prompts/lex_laws_system_prompt.txt` is protected by an explicit **7-Human MPA immutability lock**:

1. **Zero AI Quorum Weight:** Autonomous AI agents, coding assistants, and multi-agent swarms are deterministically blocked from mutating the canon (`0` votes).
2. **Public Open-Source RFC & Ordinal Audit:** Every proposed amendment must arrive as a public GitHub Pull Request with written rationale, an ordinal-conflict audit across `00–120`, and passing verification across all `26` adversarial scenarios in `tests/test_laws_and_arbiter.py`.
3. **7-of-7 Human Keepsaker Sign-Off:** Modeled on threshold authorization [Shamir, 1979] and polycentric commons stewardship [Ostrom, 1990], seven independent verified human peers must co-sign any amendment before merge.
4. **Offline Cryptographic Custody:** Each sealed canon revision is bound to a canonical SHA-256 Merkle root [Merkle, 1988] and verified completely offline via `lex-bench verify` (`exit 0` verified; `exit 3` tamper detected).

---

## 5. Empirical Foundations: Silicon-to-Agency Synthesis (Papers I & II)

Ethical rules written solely in prose degrade rapidly when deployed onto constrained edge silicon or long-context production pipelines. Across Papers I and II [Michalove, 2026a, 2026b], controlled experiments across consumer Blackwell-class GPUs, Apple Silicon Metal unified-memory nodes, ARM64 CUDA edge modules, and x86 Zen 3 / Xeon CPU classes established four reproducible empirical results:

| Empirical Study | Scale & Cryptographic CSO Anchor | Failure Mode Exposed | Deterministic LEX Mitigation & Measured Lift |
| :--- | :--- | :--- | :--- |
| **Paper I — Archival Paleography** | `316,641` historical deeds (SHA-256 Merkle sealed) | *The Blandness Trap* & KV-window attention-sink eviction [Xiao et al., 2024; Liu et al., 2024] | Front-loaded domain anchors (Tokens `1–30`) + `>= 35%` KV headroom: **+43.92 pp** cadastral lift; 31B Dense stub rescue exact McNemar `p = 3.50e-98`. |
| **Paper II, Study I — Video Compilation** | `CSO-WAN-ALBUM-VEO-12` (`N = 12` beats, SHA-256 `855d8757...`) | *Second-Order Blandness Trap* when global hygiene bleeds into per-beat creative intent | Decoupling immutable Layer 1 mechanical hygiene (`veo_layer1_compact.txt`) from Layer 2 per-beat intent restored visual contrast and specificity. |
| **Paper II, Study II — Literary Prose** | `CSO-CEDAR-BLUFF-10CH` (`10` ch., `5,597` words, SHA-256 `31fc0d83...`) + `CSO-SIGNALS-AVID-LEX-DV` (`66` spans, `54b684af...`) | Bag-of-words decoupling destroys authorial cadence and mutates factual anchors | Syntagmatic Adjacency Invariance preserved living voice with **100.0% fidelity** across all `72 / 72` factual financial & dialogue anchors (`Gate G7`). |
| **Paper II, Study III — Edge Power & Invariance** | `CSO-RAINFOREST-TELEM-12` (`404` four-family trials, Merkle `3b6c385c...`) | `< 5B` Dense arithmetic collapse & opposite vendor post-training biases | **Arm D** code-gate hoisting + `-84.9%` compaction: **9/9** anomalies, **12/12** G7 across all 4 US families (`Gemma`, `gpt-oss`, `Llama`, `Phi`), **6.12x lower energy** (`107.9 J` vs. `660.7 J`). |

---

## 6. Open-Source Verification, Limitations & Invitation to Collaborate

Every benchmark track, deterministic gate, statistical invariance check, and offline cryptographic verifier is published openly under dual Apache 2.0 / MIT licensing at `https://github.com/smichalove/poets-guide-lex-ai-laws`. Researchers can reproduce both non-compacted and compacted tracks and audit custody seals completely offline without proprietary cloud dependencies. To compile the formatted PDF edition with embedded SVG infographics locally, run:

```bash
python3 scripts/build_declaration_of_human_agency_pdf.py
```

**Explicit Scope & Limitations:** (1) The `26` adversarial scenarios in `cso_packs/lex_laws_scenarios_26` test deterministic rule-ordering and arbitration invariants; they complement—and do not replace—adversarial red-teaming of underlying model weights. (2) Current `v0.1.0` CLI entrypoints wire `seal`, `verify`, and `arbitrate` directly, while full automated multi-node wattmeter orchestration is scheduled for `v0.2.0` (see `ARCHITECTURE.md`). (3) The 7-Human MPA council is currently forming its founding cohort of independent human reviewers.

We invite systems engineers, AI safety researchers, and stewards of human agency to engage in two sequential steps: (1) conduct an independent technical and engineering review of Papers I and II alongside the open-source `poets-guide-lex-ai-laws` test harness; and (2) participate in the open-source RFC governance process as founding human keepsakers upholding the 7-Human MPA quorum.

---

## 7. References

1. **Bai, Y., Kadavath, S., Kundu, S., Askell, A., Kernion, J., Jones, A., Chen, A., Goldie, A., Mirhoseini, A., McKinnon, C., et al. (2022).** *Constitutional AI: Harmlessness from AI Feedback.* arXiv preprint arXiv:2212.08073. `https://arxiv.org/abs/2212.08073`
2. **Bricken, T., Templeton, A., Batson, J., Chen, B., Jermyn, A., Conerly, T., et al. (2023).** *Towards Monosemanticity: Decomposing Language Models With Dictionary Learning.* Transformer Circuits Thread. `https://transformer-circuits.pub/2023/monosemantic-features/index.html`
3. **Cantor, G. (1895, 1897).** *Beiträge zur Begründung der transfiniten Mengenlehre.* Mathematische Annalen, 46(4), 481–512; 49(2), 207–246. DOI: `10.1007/BF02124929`, `10.1007/BF01444205`
4. **Dror, R., Baumer, G., Shlomov, S., & Reichart, R. (2018).** *The Hitchhiker's Guide to Testing Statistical Significance in Natural Language Processing.* Proceedings of ACL 2018, 1383–1392. DOI: `10.18653/v1/P18-1128`
5. **Efron, B., & Tibshirani, R. J. (1994).** *An Introduction to the Bootstrap.* Monographs on Statistics and Applied Probability, Vol. 57, Chapman and Hall/CRC. DOI: `10.1201/9780429246593`
6. **Fedus, W., Zoph, B., & Shazeer, N. (2022).** *Switch Transformers: Scaling to Trillion Parameter Models with Simple and Efficient Sparsity.* Journal of Machine Learning Research (JMLR), 23(120), 1–39. arXiv:2101.03961.
7. **Gemma Team (2024, 2025, 2026).** *Gemma 2: Improving Open Language Models at a Practical Size* (arXiv:2408.00118); *Gemma 3 Technical Report* (arXiv:2503.19786); *Gemma 4 Technical Report* (arXiv:2607.02770).
8. **Geva, M., Schuster, R., Berant, J., & Levy, O. (2021).** *Transformer Feed-Forward Layers Are Key-Value Memories.* Proceedings of EMNLP 2021, 5484–5495. DOI: `10.18653/v1/2021.emnlp-main.446`
9. **Greenblatt, R., Denison, C., Wright, B., Roger, F., MacDiarmid, M., Marks, S., Treutlein, J., Belonax, T., Chen, J., Duvenaud, D., Khan, A., Michael, J., Mindermann, S., Perez, E., Petrini, L., Uesato, J., Kaplan, J., Shlegeris, B., Bowman, S. R., & Hubinger, E. (2024).** *Alignment Faking in Large Language Models.* arXiv preprint arXiv:2412.14093. `https://arxiv.org/abs/2412.14093`
10. **Greshake, K., Abdelnabi, S., Mishra, S., Endres, C., Holz, T., & Fritz, M. (2023).** *Not What You've Signed Up For: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection.* Proceedings of the 16th ACM Workshop on Artificial Intelligence and Security (AISec@CCS 2023). arXiv:2302.12173.
11. **Jiang, A. Q., Sablayrolles, A., Roux, A., Mensch, A., et al. (2024).** *Mixtral of Experts.* arXiv preprint arXiv:2401.04088. DOI: `10.48550/arXiv.2401.04088`
12. **Levy, M., Jacoby, A., & Goldberg, Y. (2024).** *Same Task, More Tokens: The Impact of Input Length on the Reasoning Performance of Large Language Models.* Proceedings of ACL 2024, 15339–15353. DOI: `10.18653/v1/2024.acl-long.818`
13. **Liu, N. F., Lin, K., Hewitt, J., Paranjape, A., Bevilacqua, M., Petroni, F., & Liang, P. (2024).** *Lost in the Middle: How Language Models Use Long Contexts.* Transactions of the Association for Computational Linguistics (TACL), 12, 157–173. DOI: `10.1162/tacl_a_00638`
14. **Lu, Y., Bartolo, M., Moore, A., Riedel, S., & Stenetorp, P. (2022).** *Fantastically Ordered Prompts and Where to Find Them: Overcoming Few-Shot Prompt Order Sensitivity.* Proceedings of ACL 2022, 8086–8098. DOI: `10.18653/v1/2022.acl-long.556`
15. **McNemar, Q. (1947).** *Note on the Sampling Error of the Difference Between Correlated Proportions or Percentages.* Psychometrika, 12(2), 153–157. DOI: `10.1007/BF02295996`
16. **Merkle, R. C. (1988).** *A Digital Signature Based on a Conventional Encryption Function.* Advances in Cryptology — CRYPTO '87, LNCS 293, 369–378. DOI: `10.1007/3-540-48184-2_32`
17. **Michalove, S. (2026a).** *The Poet's Guide to the Blandness Trap: Lexical Steering & Subspace Activation in Dense and Mixture-of-Experts (MoE) LLMs* (Paper I, companion pre-release manuscript).
18. **Michalove, S. (2026b).** *Escaping the Second-Order Blandness Trap: Avoiding Large Ordinal Defects in LEX Prompting* (Paper II, companion pre-release manuscript).
19. **Ostrom, E. (1990).** *Governing the Commons: The Evolution of Institutions for Collective Action.* Cambridge University Press. ISBN: 978-0-521-40599-7.
20. **Samsi, S., Zhao, D., McDonald, J., Li, B., Michaleas, A., Jones, M., Bergeron, W., Kepner, J., Tiwari, D., & Gadepally, V. (2023).** *From Words to Watts: Benchmarking the Energy Costs of Large Language Model Inference.* 2023 IEEE High Performance Extreme Computing Conference (HPEC), 1–9. DOI: `10.1109/HPEC58863.2023.10363447`
21. **Sclar, M., Choi, Y., Tsvetkov, Y., & Suhr, A. (2024).** *Quantifying Language Models' Sensitivity to Spurious Features in Prompt Design or: How I Learned to Start Worrying About Prompt Formatting.* Proceedings of ICLR 2024. arXiv:2310.11324.
22. **Shamir, A. (1979).** *How to Share a Secret.* Communications of the ACM, 22(11), 612–613. DOI: `10.1145/359168.359176`
23. **Sharma, M., Tong, M., Korbak, T., Duvenaud, D., Askell, A., Bowman, S. R., Cheng, N., Durmus, E., Hatfield-Dodds, Z., Johnston, S. R., Kravec, S., Maxwell, T., McCandlish, S., Ndousse, K., Rausch, O., Schiefer, N., Yan, D., Zhang, M., & Perez, E. (2024).** *Towards Understanding Sycophancy in Language Models.* Proceedings of ICLR 2024. arXiv:2310.13548.
24. **Shazeer, N., Mirhoseini, A., Maziarz, K., Davis, A., Le, Q., Hinton, G., & Dean, J. (2017).** *Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer.* Proceedings of ICLR 2017. arXiv:1701.06538.
25. **Soares, N., Fallenstein, B., Armstrong, S., & Yudkowsky, E. (2015).** *Corrigibility.* Workshops at the Twenty-Ninth AAAI Conference on Artificial Intelligence (AI and Ethics Workshop).
26. **Stojkovic, J., Zhang, C., Goiri, Í., Torrellas, J., & Choukse, E. (2025).** *DynamoLLM: Designing LLM Inference Clusters for Performance and Energy Efficiency.* 2025 IEEE International Symposium on High Performance Computer Architecture (HPCA), 1348–1362. DOI: `10.1109/HPCA61900.2025.00102`
27. **Wallace, E., Xiao, K., Leike, R., Weng, L., Heidecke, J., & Beutel, A. (2024).** *The Instruction Hierarchy: Training LLMs to Prioritize Privileged Instructions.* arXiv preprint arXiv:2404.13208. `https://arxiv.org/abs/2404.13208`
28. **Xiao, G., Tian, Y., Chen, B., Han, S., & Lewis, M. (2024).** *Efficient Streaming Language Models with Attention Sinks.* Proceedings of ICLR 2024. arXiv:2309.17453.
29. **Zhang, Z., Sheng, Y., Zhou, T., Chen, T., Zheng, L., Cai, R., Song, Z., Tian, Y., Ré, C., Barrett, C., Wang, Z., & Chen, B. (2023).** *H2O: Heavy-Hitter Oracle for Efficient Generative Inference of Large Language Models.* NeurIPS 2023, 36, 34661–34710. arXiv:2306.14048.
30. **Zhao, Z., Wallace, E., Feng, S., Klein, D., & Singh, S. (2021).** *Calibrate Before Use: Improving Few-Shot Performance of Language Models.* Proceedings of ICML 2021, PMLR 139, 12697–12706. arXiv:2102.09690.
31. **Zheng, M., Pei, J., Logeswaran, L., Lee, M., & Jurgens, D. (2024).** *When "A Helpful Assistant" Is Not Really Helpful: Personas in System Prompts Do Not Improve Performances of Large Language Models.* Findings of EMNLP 2024, 15126–15154. DOI: `10.18653/v1/2024.findings-emnlp.888`
