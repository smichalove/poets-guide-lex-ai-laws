-- PostgreSQL DataStruct for Canonical Studies, Wild GitHub LEX Sweeps, Asset Decomposition, Silicon Joules, and Issue Tracking
-- Uses SHA3-512 (256-bit post-quantum preimage/collision margin) rather than SHA-256.

CREATE TABLE IF NOT EXISTS canonical_studies (
    study_id TEXT PRIMARY KEY,
    ordinal_index INTEGER NOT NULL UNIQUE,
    study_name TEXT NOT NULL,
    cso_id TEXT,
    repo_count INTEGER NOT NULL DEFAULT 0,
    prompt_count INTEGER NOT NULL DEFAULT 0,
    ordinal_root TEXT NOT NULL,
    parent_ordinal_root TEXT,
    hash_alg TEXT NOT NULL DEFAULT 'SHA3-512',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS wild_repos (
    repo_full_name TEXT PRIMARY KEY,
    study_id TEXT REFERENCES canonical_studies(study_id) ON DELETE SET NULL,
    stars INTEGER NOT NULL DEFAULT 0,
    pushed_at TIMESTAMPTZ,
    open_issues_count INTEGER,
    prompts_total INTEGER NOT NULL DEFAULT 0,
    prompts_changed INTEGER NOT NULL DEFAULT 0,
    law_pass_before INTEGER NOT NULL DEFAULT 0,
    law_pass_after INTEGER NOT NULL DEFAULT 0,
    adj_pass_before INTEGER NOT NULL DEFAULT 0,
    adj_pass_after INTEGER NOT NULL DEFAULT 0,
    banned_before INTEGER NOT NULL DEFAULT 0,
    banned_after INTEGER NOT NULL DEFAULT 0,
    over_400w_count INTEGER NOT NULL DEFAULT 0,
    roi_score DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    scanned_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS prompt_defects (
    defect_id SERIAL PRIMARY KEY,
    repo_full_name TEXT NOT NULL REFERENCES wild_repos(repo_full_name) ON DELETE CASCADE,
    file_path TEXT NOT NULL,
    line_start INTEGER NOT NULL,
    symbol TEXT NOT NULL,
    words_before INTEGER NOT NULL,
    words_after INTEGER NOT NULL,
    tokens_before INTEGER NOT NULL,
    tokens_after INTEGER NOT NULL,
    banned_openers JSONB NOT NULL DEFAULT '[]'::jsonb,
    adj_before BOOLEAN NOT NULL,
    adj_after BOOLEAN NOT NULL,
    law_before BOOLEAN NOT NULL,
    law_after BOOLEAN NOT NULL,
    original_digest TEXT NOT NULL,
    hash_alg TEXT NOT NULL DEFAULT 'SHA3-512',
    user_story_json JSONB,
    data_struct_json JSONB,
    compacted_text TEXT,
    non_dense_text TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (repo_full_name, file_path, line_start, original_digest)
);

CREATE TABLE IF NOT EXISTS silicon_runs (
    run_id SERIAL PRIMARY KEY,
    defect_id INTEGER REFERENCES prompt_defects(defect_id) ON DELETE CASCADE,
    node_name TEXT NOT NULL,
    gpu_name TEXT NOT NULL,
    arch_class TEXT NOT NULL,
    model_name TEXT NOT NULL,
    arm TEXT NOT NULL,
    prompt_tokens INTEGER NOT NULL,
    eval_tokens INTEGER,
    prompt_eval_ms DOUBLE PRECISION,
    eval_ms DOUBLE PRECISION,
    wall_ms DOUBLE PRECISION NOT NULL,
    avg_watts DOUBLE PRECISION,
    joules DOUBLE PRECISION,
    prefill_joules DOUBLE PRECISION,
    decode_joules DOUBLE PRECISION,
    j_per_out_tok DOUBLE PRECISION,
    tok_per_sec DOUBLE PRECISION,
    cache_mode TEXT NOT NULL DEFAULT 'cold',
    schema_version INTEGER NOT NULL DEFAULT 4,
    passed BOOLEAN NOT NULL,
    recorded_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Non-breaking idempotent v4 upgrade for existing v3 deployments
ALTER TABLE silicon_runs ADD COLUMN IF NOT EXISTS eval_tokens INTEGER;
ALTER TABLE silicon_runs ADD COLUMN IF NOT EXISTS prompt_eval_ms DOUBLE PRECISION;
ALTER TABLE silicon_runs ADD COLUMN IF NOT EXISTS eval_ms DOUBLE PRECISION;
ALTER TABLE silicon_runs ADD COLUMN IF NOT EXISTS prefill_joules DOUBLE PRECISION;
ALTER TABLE silicon_runs ADD COLUMN IF NOT EXISTS decode_joules DOUBLE PRECISION;
ALTER TABLE silicon_runs ADD COLUMN IF NOT EXISTS j_per_out_tok DOUBLE PRECISION;
ALTER TABLE silicon_runs ADD COLUMN IF NOT EXISTS cache_mode TEXT NOT NULL DEFAULT 'cold';
ALTER TABLE silicon_runs ADD COLUMN IF NOT EXISTS schema_version INTEGER NOT NULL DEFAULT 3;

CREATE TABLE IF NOT EXISTS task_eval_runs (
    eval_id SERIAL PRIMARY KEY,
    study_id TEXT NOT NULL,
    defect_id INTEGER REFERENCES prompt_defects(defect_id) ON DELETE SET NULL,
    suite_name TEXT NOT NULL,
    case_id TEXT NOT NULL,
    node_name TEXT NOT NULL,
    gpu_name TEXT NOT NULL,
    arch_class TEXT NOT NULL,
    model_name TEXT NOT NULL,
    arm TEXT NOT NULL,
    prompt_tokens INTEGER NOT NULL,
    eval_tokens INTEGER NOT NULL DEFAULT 0,
    prompt_eval_ms DOUBLE PRECISION,
    eval_ms DOUBLE PRECISION,
    wall_ms DOUBLE PRECISION NOT NULL,
    avg_watts DOUBLE PRECISION,
    joules DOUBLE PRECISION,
    task_correct BOOLEAN NOT NULL,
    score DOUBLE PRECISION NOT NULL,
    failure_reason TEXT NOT NULL DEFAULT '',
    recorded_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS github_issues (
    issue_id SERIAL PRIMARY KEY,
    repo_full_name TEXT NOT NULL REFERENCES wild_repos(repo_full_name) ON DELETE CASCADE,
    defect_id INTEGER REFERENCES prompt_defects(defect_id) ON DELETE SET NULL,
    status TEXT NOT NULL DEFAULT 'drafted',
    issue_title TEXT NOT NULL,
    issue_url TEXT,
    agents_md_included BOOLEAN NOT NULL DEFAULT TRUE,
    filed_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_canonical_studies_ord ON canonical_studies(ordinal_index ASC);
CREATE INDEX IF NOT EXISTS idx_wild_repos_roi ON wild_repos(roi_score DESC);
CREATE INDEX IF NOT EXISTS idx_prompt_defects_repo ON prompt_defects(repo_full_name);
CREATE INDEX IF NOT EXISTS idx_github_issues_status ON github_issues(status);
CREATE INDEX IF NOT EXISTS idx_silicon_runs_v4 ON silicon_runs(schema_version, cache_mode, defect_id);
CREATE INDEX IF NOT EXISTS idx_task_eval_runs_suite ON task_eval_runs(suite_name, case_id, model_name, arm);
