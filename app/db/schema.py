from __future__ import annotations

import sqlite3


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS candidates (
    candidate_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    country TEXT NOT NULL,
    degree_or_experience TEXT NOT NULL CHECK (degree_or_experience IN ('Yes', 'No')),
    email TEXT UNIQUE,
    password_hash TEXT,
    source TEXT NOT NULL CHECK (source IN ('dataset', 'ui')),
    created_at TEXT NOT NULL
);
CREATE UNIQUE INDEX IF NOT EXISTS idx_ui_candidate_name_country
    ON candidates(name, country) WHERE source = 'ui';
CREATE TABLE IF NOT EXISTS staff_users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS attempt_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    candidate_id TEXT NOT NULL REFERENCES candidates(candidate_id),
    level TEXT NOT NULL,
    exam_date TEXT NOT NULL,
    result TEXT NOT NULL CHECK (result IN ('Pass', 'Fail'))
);
CREATE TABLE IF NOT EXISTS registration_requests (
    request_id TEXT PRIMARY KEY,
    candidate_id TEXT NOT NULL REFERENCES candidates(candidate_id),
    requested_level TEXT NOT NULL,
    exam_window TEXT NOT NULL,
    registration_timestamp TEXT NOT NULL,
    waiver_codes TEXT,
    source TEXT NOT NULL CHECK (source IN ('dataset', 'ui'))
);
CREATE TABLE IF NOT EXISTS batch_runs (
    run_id TEXT PRIMARY KEY,
    correlation_id TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('completed', 'failed')),
    decision_counts TEXT NOT NULL,
    fee_tier_counts TEXT NOT NULL,
    expected_revenue_cents INTEGER NOT NULL,
    created_at TEXT NOT NULL,
    completed_at TEXT
);
CREATE TABLE IF NOT EXISTS decisions_audit (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    correlation_id TEXT NOT NULL,
    batch_run_id TEXT REFERENCES batch_runs(run_id),
    candidate_id TEXT NOT NULL REFERENCES candidates(candidate_id),
    request_id TEXT REFERENCES registration_requests(request_id),
    requested_level TEXT NOT NULL,
    decision TEXT NOT NULL CHECK (decision IN ('eligible', 'ineligible')),
    reason_codes TEXT NOT NULL,
    assumptions_applied TEXT NOT NULL,
    fee_tier TEXT NOT NULL,
    base_fee_cents INTEGER NOT NULL,
    discount_cents INTEGER NOT NULL,
    final_fee_cents INTEGER NOT NULL CHECK (final_fee_cents >= 0),
    rule_version TEXT NOT NULL,
    source TEXT NOT NULL CHECK (source IN ('batch', 'candidate_ui', 'reviewer')),
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS talk_to_data_messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    candidate_focus_id TEXT REFERENCES candidates(candidate_id),
    role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
    content TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_attempt_candidate ON attempt_history(candidate_id);
CREATE INDEX IF NOT EXISTS idx_request_candidate ON registration_requests(candidate_id);
CREATE INDEX IF NOT EXISTS idx_audit_candidate ON decisions_audit(candidate_id);
CREATE INDEX IF NOT EXISTS idx_message_session ON talk_to_data_messages(session_id);
"""


def initialize_schema(connection: sqlite3.Connection) -> None:
    connection.executescript(SCHEMA_SQL)
    connection.commit()
