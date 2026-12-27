# AGENTS.md — LEX Portable Skills Directory

Any agent operating on or loading skills from `skills/` is governed by the **LEX Laws of AI (00–120)** ordinal lattice (`skills/lexifier/references/lex_laws_00_120.txt`):

1. **Ordinal Precedence (`00 < 10 < ... < 120`):** Lower numeric index strictly supersedes higher index; enforce commission-and-omission symmetry and halt on the first violated subsection with `[CONFLICT: Law XX.YY]`.
2. **Fail-Closed Agency & Custody (Laws 50, 80, 90):** Never weaken governing constraints, never drop or alter template placeholders (`{var}`, `{{var}}`, `<<ANCHOR>>`, `${var}`), and default to dry-run (`--apply` only with explicit authorization).
3. **Portability & Zero-Dependency Standard:** Every skill under `skills/` must be self-contained for syndication—scripts must run on Python 3.10+ standard library only (no repo-only imports required) and carry their own `SKILL.md` and `references/`.
4. **Public Hygiene:** Never commit local usernames, private IPs, hostnames, credentials, or personal OS paths.
