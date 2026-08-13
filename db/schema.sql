PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS candidate_registration (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_row_number INTEGER,
    application_id TEXT NOT NULL,
    candidate_id TEXT NOT NULL,
    candidate_name TEXT,
    exam_level TEXT,
    prerequisite_completed TEXT,
    registration_date TEXT,
    registration_deadline TEXT,
    identity_document_present TEXT,
    payment_status TEXT,
    duplicate_registration TEXT,
    raw_payload TEXT,
    created_at TEXT NOT NULL,
    processed_at TEXT
);

CREATE TABLE IF NOT EXISTS assessment_result (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    candidate_registration_id INTEGER NOT NULL,
    outcome TEXT NOT NULL,
    reason TEXT NOT NULL,
    rule_priority INTEGER NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY(candidate_registration_id) REFERENCES candidate_registration(id)
);

CREATE TABLE IF NOT EXISTS triggered_rule (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    assessment_result_id INTEGER NOT NULL,
    rule_code TEXT NOT NULL,
    rule_description TEXT NOT NULL,
    matched_value TEXT,
    FOREIGN KEY(assessment_result_id) REFERENCES assessment_result(id)
);

CREATE TABLE IF NOT EXISTS review_decision (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    assessment_result_id INTEGER NOT NULL,
    reviewer_role TEXT,
    reviewer_name TEXT,
    decision TEXT NOT NULL,
    comment TEXT,
    reviewed_at TEXT NOT NULL,
    FOREIGN KEY(assessment_result_id) REFERENCES assessment_result(id)
);

CREATE TABLE IF NOT EXISTS invalid_record (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_row_number INTEGER,
    raw_payload TEXT NOT NULL,
    validation_errors TEXT NOT NULL,
    created_at TEXT NOT NULL
);
