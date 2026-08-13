# Implementation Plan: Candidate Registration Eligibility

**Branch**: `001-candidate-registration-eligibility` | **Date**: 2026-08-13 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/001-candidate-registration-eligibility/spec.md`

## BRD Compliance

This implementation plan is derived directly from the authoritative BRD and the confirmed workbook contract. Every functional requirement and rule decision in this plan is subordinate to the BRD. If a requirement, rule, or workflow step cannot be traced to the BRD or the source workbook, it is treated as out of scope for this Phase 1 implementation.

## Summary

This Phase 1 feature builds a local Streamlit application that reads one .xlsx eligibility workbook, validates the required fields from the source file, applies deterministic business rules, stores valid results in SQLite, and routes manual-review records into a shared queue for reviewer action. The work is intentionally narrow and auditable, with a strong focus on explainability, local-only operation, and test coverage for the business rules.

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**: Streamlit, pandas, openpyxl, pytest, SQLite standard library, and LangGraph for workflow orchestration

**Source File**: `C:\Users\YashMohan\Downloads\Phase_1_Candidate_Registration_Synthetic_Data_100.xlsx`

**Source Sheet**: `Candidate_Data`

**Source Schema**: `Application ID`, `Candidate ID`, `Candidate Name`, `Exam Level`, `Prerequisite Completed`, `Registration Date`, `Registration Deadline`, `Identity Document Present`, `Payment Status`, and `Duplicate Registration`

**Storage**: SQLite local database file in the project working directory

**Testing**: pytest with direct rule and data-validation tests

**Target Platform**: Local desktop environment running Streamlit in a developer workstation

**Project Type**: Local web application / workflow app

**Performance Goals**: Process the supplied 100-record file quickly enough for a simple end-to-end workflow, typically within a few seconds on a local workstation

**Constraints**: Local-only operation, single-file input, no external services, no enterprise auth, no dashboard reporting, no production deployment, and no replacement of the rule engine by LangGraph or any other agentic layer

**Scale/Scope**: One dataset of 100 records, minimal data model, one shared manual review queue, single-user local workflow for Phase 1
**Business Rule Contract**: The rule engine uses three clear decision categories. BR-03 applies to blocking conditions such as the candidate not having the prerequisite, not having identity proof, not paying, being flagged as a duplicate registration, or missing the registration deadline. BR-04 applies when a record is valid enough to continue but still ambiguous enough to require human review. BR-05 is the default eligible path when validation passes and no blocking or exception condition is matched.
**Agentic Layer**: LangGraph is used as the minimal workflow orchestration layer for process coordination and explanation support. It coordinates the steps of ingestion, validation, rule evaluation, storage, and reviewer handoff, but it does not determine the final eligibility outcome.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

This plan complies with the governing constitution:

- Rule-driven processing is the primary decision mechanism, which matches the requirement to implement explicit BR-01 through BR-05 logic.
- Explainability is required; every record must retain its outcome, reason, and triggered rules.
- Local-first scope is preserved; no enterprise integration, dashboarding, or production scaling is included.
- Data validation and invalid-row tracking are required and are reflected in the processing and persistence design.
- Human review is retained for exception cases, with a shared queue and reviewer comments.
- Streamlit is required for the UI, SQLite is required for storage, pytest is required for tests, and snake_case naming is required.
- The project remains intentionally narrow and does not expand beyond the Phase 1 use case.

## Implementation Readiness Gate

Before coding begins, the following must be confirmed and written into the source-of-truth requirement set:

- exact BR-01 through BR-05 rule conditions and final business outcomes,
- exact input columns and validation rules for the Excel file,
- the authoritative definition of invalid rows versus manual-review rows,
- and the approved reviewer comment behavior.

This project is ready for implementation once the rule contract, source workbook contract, and reviewer workflow behavior are recorded. The current implementation contract is explicit: the source workbook and its exact column set are confirmed, the rule engine remains the decision authority, and LangGraph is limited to process orchestration and explanation support.

## Project Structure

### Documentation (this feature)

```text
specs/001-candidate-registration-eligibility/
├── plan.md              # This file
├── research.md          # Decision log for technical choices
├── data-model.md        # Entity and schema design
├── quickstart.md        # Run and validation guide
├── contracts/           # Local app contract notes (no external API contract required)
├── checklist/ or checklists/  # requirement validation notes
└── spec.md              # Approved feature specification
```

### Source Code (repository root)

```text
app/
├── __init__.py
├── main.py
├── config.py
├── db.py
├── models.py
├── services/
│   ├── __init__.py
│   ├── file_processor.py
│   ├── rule_engine.py
│   ├── review_service.py
│   └── validation_service.py
├── ui/
│   ├── analyst_view.py
│   ├── reviewer_view.py
│   └── summary_view.py
└── utils/
    ├── dates.py
    └── normalization.py

db/
├── candidate_eligibility.db
└── schema.sql

tests/
├── test_rule_engine.py
├── test_validation.py
├── test_processor.py
├── test_review_workflow.py
└── test_integration.py

data/
├── sample.xlsx
└── invalid_rows.csv
```

**Structure Decision**: A single local application structure is sufficient because the feature is a focused workflow app, not a distributed system. Business logic is centralized in the service layer, UI logic is separated into analyst and reviewer views, and persistence stays in a small SQLite layer.

## Complexity Tracking

No constitution violations require exception handling or broader architectural complexity. The design remains intentionally simple and within the Phase 1 boundaries.
