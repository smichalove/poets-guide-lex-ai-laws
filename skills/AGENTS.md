# AGENTS.md — LEX Portable Skills Governance & Code-Quality Gate

Enforce, audit, and verify every skill edit, prompt rewrite, and Python script deterministically under the **LEX Laws of AI (00–120)** ([`lex_laws_00_120.txt`](./lexifier/references/lex_laws_00_120.txt)).

## Mandatory Execution Gates (Zero Exceptions)

1. **Ordinal Precedence (`00 < 10 < ... < 120`):** Lower numeric index strictly supersedes higher index; enforce commission-and-omission symmetry and halt on the first violated subsection with `[CONFLICT: Law XX.YY]`.
2. **Code Quality & Docstring Gate (AST-Verified):** Give every new or modified class, method, function, and test a concise docstring; keep functions single-purpose with shallow nesting; never ship untested edits. Verify `0` missing docstrings via `ast.parse()` before every commit.
3. **Fail-Closed Agency & Custody (Laws 50, 80, 90):** Never weaken governing constraints, never drop or alter template placeholders (`{var}`, `{{var}}`, `<<ANCHOR>>`, `${var}`), and default to dry-run (`--apply` only on explicit authorization).
4. **Standalone Portability:** Every skill under `skills/` must run on Python 3.10+ standard library only (no repo-only imports) and bundle its own `SKILL.md`, `scripts/`, and `references/`.
5. **Public Hygiene Gate:** Run `audit_public_hygiene.py` (`0` violations) before any commit; never embed usernames, private IPs, hostnames, credentials, or personal OS paths.
