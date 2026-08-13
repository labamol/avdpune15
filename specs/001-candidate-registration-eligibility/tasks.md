# Tasks: Candidate Registration Eligibility

**Input**: Design documents from `/specs/001-candidate-registration-eligibility/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, quickstart.md

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Initialize the local Python app structure, database bootstrap, and baseline dependencies.

- [x] T001 Create the project structure under `app/`, `db/`, `tests/`, and `data/` per the implementation plan in `specs/001-candidate-registration-eligibility/plan.md`
- [x] T002 Initialize the SQLite schema in `db/schema.sql` and bootstrap the local database path in `app/db.py`
- [x] T003 Create the Streamlit entrypoint and configuration in `app/main.py` and `app/config.py`
- [x] T004 Add the required Python dependencies for `streamlit`, `pandas`, `openpyxl`, and `pytest` in `requirements.txt`

## Phase 2: Foundational Services

**Purpose**: Establish the shared validation, persistence, and business-rule foundation used by all user stories.

- [x] T005 Implement the base data models and enums in `app/models.py`
- [x] T006 Implement SQLite persistence helpers in `app/db.py`
- [x] T007 Implement schema validation and required-column checks in `app/services/validation_service.py`
- [x] T008 Implement raw-row capture and invalid-record persistence in `app/services/file_processor.py`
- [x] T009 Implement the rule-evaluation contract and precedence logic in `app/services/rule_engine.py`
- [x] T010 [P] Create the initial pytest structure for validation and rule tests in `tests/test_validation.py` and `tests/test_rule_engine.py`

## Phase 3: User Story 1 - Process the registration file

**User Story Goal**: A Registration Analyst can upload a single .xlsx file, validate it, and process all records into rule-driven outcomes.

**Independent Test Criteria**: Given a valid input file, the process produces one outcome per record, persists valid results, and stores invalid rows separately.

- [x] T011 [US1] Implement Excel upload parsing in `app/services/file_processor.py`
- [x] T012 [US1] Validate required headers and required-column existence in `app/services/validation_service.py`
- [x] T013 [US1] Capture malformed, blank, duplicate, or re-uploaded data rows as invalid or duplicate-record exceptions in `app/services/file_processor.py`
- [x] T014 [US1] Implement BR-01 and BR-02 validation failures and duplicate-registration detection in `app/services/rule_engine.py`
- [x] T015 [US1] Implement BR-03, BR-04, and BR-05 final outcome resolution with precedence in `app/services/rule_engine.py`
- [x] T016 [US1] Persist valid outcomes, triggered rules, and raw payloads in `app/db.py` and `app/services/file_processor.py`
- [x] T017 [US1] Build the analyst upload and summary view in `app/ui/analyst_view.py`
- [x] T018 [US1] Connect the processing flow to the Streamlit UI in `app/main.py`
- [x] T019 [P] [US1] Add processing validation tests for valid and invalid files in `tests/test_processor.py`

## Phase 4: User Story 2 - Review exception cases

**User Story Goal**: An Operations Reviewer can open the manual review queue, preserve the original automated decision, and record an approve/reject action with a comment.

**Independent Test Criteria**: Given a manual-review record, the reviewer can inspect the original assessment and then save a decision while retaining the automated result.

- [x] T020 [US2] Implement the manual-review queue query and retrieval logic in `app/services/review_service.py`
- [x] T021 [US2] Preserve the automated assessment alongside the reviewer decision in `app/services/review_service.py` and `app/db.py`
- [x] T022 [US2] Implement reviewer approval/rejection with required comment persistence in `app/services/review_service.py`; blank reviewer input must be stored as `No comment provided`
- [x] T023 [US2] Build the reviewer queue and decision UI in `app/ui/reviewer_view.py`
- [x] T024 [US2] Wire the manual-review actions into the Streamlit application in `app/main.py`
- [x] T025 [P] [US2] Add reviewer workflow tests in `tests/test_review_workflow.py` covering duplicate-reupload detection, approve/reject decisions, and blank-comment normalization

## Phase 5: User Story 3 - Inspect and search processed outcomes

**User Story Goal**: A Registration Analyst can search by candidate or application identifier and view the outcome, reason, and triggered rules for a processed record.

**Independent Test Criteria**: Given a stored candidate record, the analyst can locate it and inspect the final decision with supporting details.

- [x] T026 [US3] Implement candidate and application lookup in `app/services/file_processor.py` or `app/db.py`
- [x] T027 [US3] Return full record detail including triggered rules and reason from the data layer in `app/services/file_processor.py`
- [x] T028 [US3] Build the search and detail view in `app/ui/analyst_view.py`
- [x] T029 [US3] Connect the search flow to the main Streamlit app in `app/main.py`
- [x] T030 [P] [US3] Add integration checks for lookup and detail rendering in `tests/test_integration.py`

## Phase 6: Polish and Cross-Cutting Concerns

**Purpose**: Close functional gaps, final runtime polish, and validation of the local workflow.

- [x] T031 Review and finalize the LangGraph orchestration boundary in `app/main.py` and the design docs so it coordinates workflow only and never replaces rule-based decisions
- [x] T032 Finalize local-only workflow polish and minimal Streamlit UX consistency in `app/ui/analyst_view.py`, `app/ui/reviewer_view.py`, and `app/main.py`
- [x] T033 Review traceability and auditability across saved results, invalid rows, and reviewer decisions in `app/db.py` and `app/services/*`
- [x] T034 Run the full pytest suite and address remaining failures in `tests/` and `app/`
- [x] T035 Validate the quickstart instructions and local run flow in `specs/001-candidate-registration-eligibility/quickstart.md`

## Dependencies

- Setup and foundational tasks must complete before any user story work begins.
- US1 must complete before US2 and US3 because the DB schema, rule engine, and processing flow are shared dependencies.
- US2 depends on US1 for manual-review queue data and persisted automated assessments.
- US3 depends on US1 and US2 for search data and review history visibility.

## Parallel Execution Examples

- Parallelizable tasks:
  - T010 can run alongside T005-T009 once the data model and DB structure are defined.
  - T019 and T025 can be executed in parallel after the US1 and US2 service logic is implemented.
  - T030 can run in parallel with the final UI polish once the search and detail paths are complete.

## Implementation Strategy

- MVP first: complete US1 and the shared rule engine before adding the reviewer queue or detailed search flows.
- Incremental delivery: implement the analyst upload/processing path first, then human review, then search/detail inspection.
- Local-first validation: keep the app focused on one file, one local database, and minimal operational review screens.

## Notes

- The BRD and the approved source workbook remain the authoritative source of truth for the functional requirements and business rules.
- The rule engine remains the authoritative source of final eligibility decisions.
- LangGraph is treated as workflow orchestration only and must not override persisted rule outputs.
- All task descriptions include exact file paths to keep execution specific and implementable without extra clarification.
- No task may broaden the product beyond the BRD-defined Phase 1 scope.

## Phase 7: Convergence

- [x] T036 Define and enforce complete duplicate/re-upload and invalid-row handling for the BRD-defined blocking conditions before final outcome assignment per FR-003, FR-006, FR-010, and BR-03 (partial)
- [x] T037 Add missing validation coverage for US1, US2, and US3 processing, reviewer, and lookup flows in `tests/test_processor.py`, `tests/test_review_workflow.py`, and `tests/test_integration.py` per FR-012, FR-015, FR-017, SC-004, and SC-007 (partial)
- [x] T038 Finalize the LangGraph orchestration boundary so it coordinates workflow only and never replaces the rule engine per FR-023, FR-024, and Constitution I/II (partial)
- [x] T039 Validate the local Streamlit quickstart and final analyst/reviewer operating flow to confirm the app runs cleanly and remains within the Phase 1 scope per T035, SC-004, SC-005, SC-006, and SC-007 (partial)
