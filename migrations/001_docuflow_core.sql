-- DocuFlow AI PostgreSQL 17 / Supabase core schema
CREATE TABLE IF NOT EXISTS df_documents (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    doc_type TEXT NOT NULL,
    counterparty TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'in_review',
    risk_score INTEGER NOT NULL DEFAULT 0,
    risk_level TEXT NOT NULL DEFAULT 'low',
    storage_key TEXT,
    content TEXT NOT NULL DEFAULT '',
    owner_email TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS df_clauses (
    id TEXT PRIMARY KEY,
    document_id TEXT NOT NULL,
    clause_type TEXT NOT NULL,
    severity TEXT NOT NULL,
    excerpt TEXT NOT NULL,
    recommendation TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS df_reviews (
    id TEXT PRIMARY KEY,
    document_id TEXT NOT NULL,
    risk_score INTEGER NOT NULL,
    risk_level TEXT NOT NULL,
    summary TEXT NOT NULL,
    runtime TEXT NOT NULL DEFAULT 'python',
    duration_ms REAL NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS df_comments (
    id TEXT PRIMARY KEY,
    document_id TEXT NOT NULL,
    author TEXT NOT NULL,
    body TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
