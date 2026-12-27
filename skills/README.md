# LEX Skills

Portable, self-contained agent skills governed by the **LEX Laws of AI (00–120)** ordinal lattice.

## Available Skills

- **[`lexifier/`](./lexifier/SKILL.md)** — Audits and rewrites LLM prompts embedded in Python ASTs or standalone prompt files (Ollama-default semantic compaction with fail-closed placeholder verification and `--no-ollama` stdlib-only deterministic fallback).

## Standalone Installation / Syndication

Copy `skills/lexifier/` into your agent's skills directory (for example `~/.gemini/config/skills/lexifier/`) or run the script directly with Python 3.10+ (zero external dependencies):

```bash
python3 skills/lexifier/scripts/lexify.py /path/to/ai_repo
```

See [`lexifier/SKILL.md`](./lexifier/SKILL.md) and [`lexifier/references/lex_laws_00_120.txt`](./lexifier/references/lex_laws_00_120.txt) for full usage and governing constraints.
