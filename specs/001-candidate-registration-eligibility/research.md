# Research and Design Notes

## Decision Summary

This feature is intentionally defined as a local-first eligibility workflow, not a generic Excel ingestion product. The central decision is to keep the rule engine deterministic and explicit so that every result is explainable, auditable, and easy to test.

## Confirmed Source Workbook Contract

The authoritative Phase 1 input file is the workbook located at `C:\Users\YashMohan\Downloads\Phase_1_Candidate_Registration_Synthetic_Data_100.xlsx`.

The required worksheet is `Candidate_Data` and it contains the following source columns:
- `Application ID`
- `Candidate ID`
- `Candidate Name`
- `Exam Level`
- `Prerequisite Completed`
- `Registration Date`
- `Registration Deadline`
- `Identity Document Present`
- `Payment Status`
- `Duplicate Registration`

These column names are the source-of-truth contract for input validation and mapping into canonical snake_case fields in the application model.

## Technical Decisions

### 1. Python + Streamlit for the Phase 1 experience
- Python is the required implementation language for the project.
- Streamlit is the UI layer because it fits a lightweight local operational workflow with minimal setup cost.
- This choice keeps the solution accessible to analysts and reviewers without adding a full frontend stack.

### 1A. LangGraph workflow orchestration layer
- LangGraph is included as the workflow orchestration layer for this project.
- It is used to coordinate the processing stages: upload, validation, rule evaluation, persistence, and manual-review handoff.
- It may support short explanations or workflow summaries, but it does not make the final eligibility decision or replace the rule engine.

### 2. pandas and openpyxl for Excel processing
- pandas handles tabular parsing and normalization efficiently.
- openpyxl provides dependable .xlsx support and file-level validation.
- This combination is adequate for a single-file workflow containing 100 synthetic records.

### 3. SQLite for persistence
- SQLite is sufficient for local, auditable persistence.
- It supports simple transaction records, review history, and search use cases without introducing database infrastructure complexity.

### 4. Deterministic business-rule engine
- Eligibility decisions are computed with explicit precedence: INELIGIBLE > MANUAL REVIEW > ELIGIBLE.
- Rule execution is based on business-defined conditions, not LLM inference.
- This ensures consistent and reviewable results.

### 5. Human review as a separate workflow
- Any record that triggers manual review is placed into a shared review queue.
- The reviewer sees the original automated assessment, the triggered rules, and the candidate record details.
- The reviewer decision is preserved alongside the original system-generated outcome.

### 6. Invalid rows are isolated, not dropped
- Rows missing required values or malformed fields are stored separately for review.
- This prevents the whole file from failing because of a few bad rows and preserves auditability.

## Scope Boundaries

The feature remains intentionally narrow:
- single .xlsx input file
- local-only processing
- no dashboards
- no charting
- no production deployment
- no enterprise auth
- no multi-file or enterprise-integrated workflow in Phase 1

## Risks and Mitigations

### Rule ambiguity
- Risk: unclear business definitions can create inconsistent decisions.
- Mitigation: definitions must be captured as explicit rules and validated through tests.

### Invalid data handling
- Risk: malformed rows can break the run or disappear silently.
- Mitigation: invalid rows are routed to a separate review table and surfaced in the workflow.

### Explainability gaps
- Risk: analysts cannot understand why a result happened.
- Mitigation: each record stores outcome, reason, and triggered rules.

## Phase 1 Rule Contract Summary

For this synthetic workbook, the default implementation contract is:
- BR-03 = INELIGIBLE when the record is missing prerequisite completion, identity proof, payment completion, or has a duplicate-registration flag or a registration date beyond the deadline.
- BR-04 = MANUAL REVIEW when the record is valid enough for processing but still contains an ambiguity or exception that requires operational judgment.
- BR-05 = ELIGIBLE when all required data is valid, no blocking condition is matched, and no exception condition is present.

This contract is intentionally explicit so that the rule engine and the source dataset remain aligned during Phase 1 implementation.

## Optional Future Direction

LangGraph may be considered later for orchestration or workflow orchestration, but not for final eligibility decisions in Phase 1. The rule engine remains authoritative because business compliance and explainability are higher priority than workflow abstraction.
