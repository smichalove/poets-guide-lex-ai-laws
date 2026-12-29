-- Copyright (c) 2026 Steven Michalove
-- SPDX-License-Identifier: MIT OR Apache-2.0
-- Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).

CREATE TABLE IF NOT EXISTS canonical_studies (
    study_id TEXT PRIMARY KEY,
    ordinal_index INTEGER NOT NULL UNIQUE,
    study_name TEXT NOT NULL,
    cso_id TEXT NOT NULL,
    repo_count INTEGER NOT NULL DEFAULT 0,
    prompt_count INTEGER NOT NULL DEFAULT 0,
    ordinal_root TEXT NOT NULL,
    parent_ordinal_root TEXT,
    hash_alg TEXT NOT NULL DEFAULT 'SHA3-512',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS wild_repos (
    repo_full_name TEXT PRIMARY KEY,
    study_id TEXT NOT NULL REFERENCES canonical_studies(study_id) ON DELETE CASCADE,
    stars INTEGER NOT NULL DEFAULT 0,
    pushed_at TEXT,
    open_issues_count INTEGER NOT NULL DEFAULT 0,
    prompts_total INTEGER NOT NULL DEFAULT 0,
    prompts_changed INTEGER NOT NULL DEFAULT 0,
    law_pass_before INTEGER NOT NULL DEFAULT 0,
    law_pass_after INTEGER NOT NULL DEFAULT 0,
    adj_pass_before INTEGER NOT NULL DEFAULT 0,
    adj_pass_after INTEGER NOT NULL DEFAULT 0,
    banned_before INTEGER NOT NULL DEFAULT 0,
    banned_after INTEGER NOT NULL DEFAULT 0,
    over_400w_count INTEGER NOT NULL DEFAULT 0,
    roi_score REAL NOT NULL DEFAULT 0.0,
    scanned_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS prompt_defects (
    defect_id INTEGER PRIMARY KEY AUTOINCREMENT,
    repo_full_name TEXT NOT NULL REFERENCES wild_repos(repo_full_name) ON DELETE CASCADE,
    file_path TEXT NOT NULL,
    line_start INTEGER NOT NULL,
    symbol TEXT NOT NULL,
    words_before INTEGER NOT NULL,
    words_after INTEGER NOT NULL,
    tokens_before INTEGER NOT NULL,
    tokens_after INTEGER NOT NULL,
    banned_openers TEXT NOT NULL DEFAULT '[]',
    adj_before INTEGER NOT NULL,
    adj_after INTEGER NOT NULL,
    law_before INTEGER NOT NULL,
    law_after INTEGER NOT NULL,
    original_digest TEXT NOT NULL,
    hash_alg TEXT NOT NULL DEFAULT 'SHA3-512',
    user_story_json TEXT NOT NULL,
    data_struct_json TEXT NOT NULL,
    compacted_text TEXT NOT NULL,
    non_dense_text TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(repo_full_name, file_path, line_start, symbol)
);

CREATE TABLE IF NOT EXISTS silicon_runs (
    run_id INTEGER PRIMARY KEY AUTOINCREMENT,
    defect_id INTEGER REFERENCES prompt_defects(defect_id) ON DELETE SET NULL,
    node_name TEXT NOT NULL,
    gpu_name TEXT NOT NULL,
    arch_class TEXT NOT NULL,
    model_name TEXT NOT NULL,
    arm TEXT NOT NULL,
    prompt_tokens INTEGER NOT NULL,
    eval_tokens INTEGER,
    prompt_eval_ms REAL,
    eval_ms REAL,
    wall_ms REAL NOT NULL,
    avg_watts REAL,
    joules REAL,
    prefill_joules REAL,
    decode_joules REAL,
    j_per_out_tok REAL,
    tok_per_sec REAL,
    cache_mode TEXT NOT NULL DEFAULT 'cold',
    schema_version INTEGER NOT NULL DEFAULT 4,
    passed INTEGER NOT NULL,
    recorded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS task_eval_runs (
    eval_id INTEGER PRIMARY KEY AUTOINCREMENT,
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
    prompt_eval_ms REAL,
    eval_ms REAL,
    wall_ms REAL NOT NULL,
    avg_watts REAL,
    joules REAL,
    task_correct INTEGER NOT NULL,
    score REAL NOT NULL,
    failure_reason TEXT NOT NULL DEFAULT '',
    recorded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS github_issues (
    issue_id INTEGER PRIMARY KEY AUTOINCREMENT,
    repo_full_name TEXT NOT NULL REFERENCES wild_repos(repo_full_name) ON DELETE CASCADE,
    defect_id INTEGER REFERENCES prompt_defects(defect_id) ON DELETE SET NULL,
    status TEXT NOT NULL DEFAULT 'drafted',
    issue_title TEXT NOT NULL,
    issue_url TEXT,
    agents_md_included INTEGER NOT NULL DEFAULT 1,
    filed_at TEXT,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
