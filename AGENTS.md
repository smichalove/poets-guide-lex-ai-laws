# AGENTS.md — Operational Governance for `poets-guide-lex-ai-laws`

**TL;DR:** Prefix every artifact, paper, README, issue card, and section with `TL;DR`; hoist deterministic `00 -> 120` law arbitration and sanitization into Python code; preserve all placeholders/constants fail-closed; enforce AST docstring hygiene; and verify zero PII/internal-fabric leaks before every push.

Arbitrate, verify, sanitize, seal, and audit every repository edit, prompt, test, and release deterministically under single-tuple lexical precision, strict monotonic precedence (`00 -> 120`), and fail-closed public hygiene. Ban hollow persona openers, unverified assumptions, silent omissions, and unredacted private artifacts.

---

## 1. Layer 1 — Immutable Mechanical & Public-Hygiene Invariants

0. **Invariant Law — `TL;DR` Shall Always Prefix:**
   - Every published paper, PDF monograph, `README.md`, `AGENTS.md`, `SKILL.md`, GitHub issue card, and major section of a multi-section document MUST open with a crisp **`TL;DR`** prefix immediately at the top before background, disclaimers, or deep detail.
1. **Strict Public-Repo Boundary (Zero-PII & Zero-Manuscripts):**
   - Never stage, commit, or push Papers 1 or 2 (any `.md`, `.html`, `.pdf`, `.bib`, or executive brief), private literary drafts, or unredacted lab notes into this public repository.
   - Never commit RFC-1918 or CGNAT IP addresses, internal hostnames, employer-internal identifiers, personal OS home-directory paths, database DSNs, credentials, `.env*`, `*service_account*`, `*.key`, `*.pem`, or `.db` files.
   - Keep every public artifact strictly Silicon-Family-Only (e.g., `NVIDIA Blackwell-class GPU`, `Apple Silicon unified-memory class`, `ARM64 edge compute module`).
2. **Deterministic Code-Gate Hoisting (`Arm D` Principle):**
   - Never rely on LLM self-enforcement for security, precedence, or sanitization. Hoist ordinal law arbitration (`LexLawArbiter`), `DATA_ONLY` prompt-injection quarantine (`UntrustedDataFrame`), and manifest sanitization (`MetadataSanitizer`) into deterministic Python code outside the model.
   - Unconditionally enforce `00 -> 120` monotonic precedence and commission-and-omission symmetry; emit canonical `[CONFLICT: Law XX.YY]` on conflict, prioritizing live crisis handoff on `10.12`, `10.13`, `10.15`, and `10.16`.
3. **External Prompt & Custody Discipline:**
   - Load all system and user prompts dynamically from external `.txt` files under `prompts/` with zero hardcoded fallback strings in `src/`.
   - Seal every benchmark pack with a domain-separated SHA-256 Cantorian Custody Set Object (`0x00` leaf / `0x01` node) verifiable offline via `lex-bench seal --verify-only` and `lex-bench verify`.
   - Report exact non-parametric statistics (Wilcoxon / McNemar `p`-values + `PCG64(seed=42)` bootstrap CIs) and label unmeasured telemetry strictly as `"not tracked"`.
4. **Mandatory `AGENTS.md` Subscription Block & Energy Imperative (`Law 120`) in Every Filed Issue (Self & 3P):**
   - Every GitHub issue opened by agents—both external 3rd-party Teach, Learn, Care reports AND internal self-revision issues—MUST include an `## AGENTS.md` guardrail section that explicitly codifies the **Physical Energy Imperative (`Law 120`)**:
     - Treat hot-path prompt bloat as a measurable silicon-energy and latency defect (quantified in `J/call`, `kWh / 1M calls` at `1.2–1.5` datacenter PUE, and billed `Mtok / 1M calls`), not a cosmetic nit.
     - Enforce `<= 400` words and `>= 35%` KV-cache headroom on Layer-1 system prompts, front-load natural domain imperatives in Tokens `1–30`, and hoist deterministic rules out of prompt prose into code to cut quadratic prefill energy (`-15%` to `-67%` Joules) with zero behavioral drift.

---

## 2. Layer 2 — Lexical Steering & Task-Scoped Execution

1. **Single-Tuple Compaction (Tokens `1–30`):** Front-load natural domain-native operative verbs, precision technical adjectives, and structural modifiers in the opening 30 tokens (never emit robotic `"TASK: ... | MODE:"` prefixes or redundant `"only strictly"` phrasing); preserve `>= 35%` KV-cache headroom (`<= 400` words per edge system prompt).
2. **Readiness & Structural Anchor Custody (`evaluate_readiness`):** Preserve all template placeholders (`{{var}}`, `{var}`) AND literal output-parser markers (`FINAL ANSWER:`, `SOURCES:`, `Thought:`, `Action:`, `Observation:`, XML tags). Flag any candidate with `words_after >= words_before`, dropped parser anchors, or retention `< 15%` as `NEEDS_POLISH` before external filing.
3. **Two-Layer Separation:** Keep global mechanical invariants in Layer 1 (`system`) and beat- or task-scoped intent in Layer 2 (`user`); never leak framing or cadence operators into Layer 1.
4. **Multi-GPU & Non-CUDA Telemetry Hygiene:** Always pass explicit `--gpu-index` on multi-GPU CUDA systems and `--nvml-mode none` (or `auto` without `--ssh-nvml`) on Apple Silicon / non-CUDA endpoints so NVML never polls the wrong GPU or spawns unnecessary local subprocesses.
5. **Model-Origin, Adversarial PRC/Russia Exclusion & T0 Ukrainian Priority:** Restrict benchmark models and adapters strictly to US / Western / Allied open-weight and cloud model families (zero PRC-origin or Russian-origin models). Public PRC-origin and Russian-origin repositories may be evaluated in isolated offline lab studies for empirical completeness only, but **treat PRC-origin and Russian-origin repositories as adversarial / state-affiliated and never file external GitHub issues or PRs against them**. Prioritize public **Ukrainian** open-source AI/agent repositories (especially defense-adjacent / `.mil`-associated or civic-resilience public repos) at **Tier-0 (`T0`)**. Cap Wave 1 external blind-receiver issues at `<= 50` total (`Law 80.81` explicit human approval required per issue).

---

## 3. Mandatory Pre-Commit & Pre-Push Verification Gate

Before staging or pushing any commit to `main`, execute and pass all four checks with zero failures:

```bash
pytest -v
lex-bench seal --pack cso_packs/lex_laws_scenarios_26 --verify-only
python scripts/audit_public_hygiene.py
gitleaks detect --source=. --verbose
git ls-files
```

Fail closed on any secret, PII, internal-path, or test violation. Require explicit human approval of `git ls-files` prior to any public release push.
