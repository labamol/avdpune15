# Feature Specification: Candidate Registration Eligibility

**Feature Branch**: `001-candidate-registration-eligibility`

**Created**: 2026-08-13

**Status**: Draft

**Input**: User description: "Create a feature specification for a local-first candidate registration eligibility application built in Python using Streamlit, pandas, openpyxl, and SQLite. Project summary: The application processes a single .xlsx file containing 100 synthetic candidate registration records. The workflow is rule-driven and deterministic. Each record must be evaluated against business rules and assigned one outcome: ELIGIBLE, MANUAL REVIEW, or INELIGIBLE. Valid processed records are stored in SQLite. Invalid rows are saved separately for review. The solution is a Phase 1 implementation intended for local use only. The user interface is minimal and built with Streamlit."

## BRD Source-of-Truth and Compliance

This feature is governed by the Business Requirements Document (BRD) and the authoritative source workbook. The BRD and the workbook are the only source of truth for functional requirements, validation rules, and outcome logic. No implementation may add, broaden, or reinterpret business logic beyond what the BRD defines for this Phase 1 workflow.

The following rules are treated as non-negotiable:
- final eligibility decisions are rule-driven and auditable,
- invalid rows are stored separately and never silently dropped,
- manual-review cases remain valid processed records with preserved original assessment,
- the workbook schema and field names are authoritative for validation,
- LangGraph may assist with orchestration only and must not override the rule engine.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Process the registration file (Priority: P1)

The Registration Analyst uploads the provided Excel file, starts processing, and expects the system to evaluate every candidate registration consistently against the eligibility rules.

**Why this priority**: This is the primary value of the feature because it reduces manual review of straightforward registrations and creates a single, auditable process for all provided records.

**Independent Test**: The analyst can upload the .xlsx file and confirm that all 100 records receive an outcome and a business-readable reason.

**Acceptance Scenarios**:

1. **Given** the file contains 100 valid registration records, **When** the analyst uploads the file and starts processing, **Then** the system evaluates every record and assigns an outcome.
2. **Given** the file contains missing or malformed values, **When** processing begins, **Then** the system records invalid rows separately for review without preventing the rest of the dataset from being processed.

---

### User Story 2 - Review exception cases (Priority: P1)

The Operations Reviewer opens the shared manual review queue and decides whether manual-review applications should be approved or rejected with a comment.

**Why this priority**: Manual review is the exception path that requires human judgment and a clear audit trail, so it must be reliable and easy to inspect.

**Independent Test**: The reviewer can open a manual-review application, inspect the original assessment and rules, and record an approval or rejection with a comment.

**Acceptance Scenarios**:

1. **Given** a candidate is classified as MANUAL REVIEW, **When** the reviewer opens the case, **Then** the system shows the original automated outcome, triggered rules, and candidate details.
2. **Given** the reviewer approves or rejects a manual-review case, **When** the decision is saved, **Then** the system retains both the automated assessment and the reviewer decision/comment.

---

### User Story 3 - Inspect and search processed outcomes (Priority: P2)

The Registration Analyst searches for an individual application and inspects the stored result to understand why a candidate was eligible, ineligible, or routed for review.

**Why this priority**: This supports explainability and operational confidence, enabling analysts to investigate and resolve exceptions without re-running the workflow from scratch.

**Independent Test**: The analyst can locate a candidate by application or candidate ID and view the final outcome and reason.

**Acceptance Scenarios**:

1. **Given** a processed application exists, **When** the analyst searches by candidate or application identifier, **Then** the relevant record is returned.
2. **Given** a searched record is displayed, **When** the analyst opens it, **Then** the outcome, triggered rules, and explanation are visible.

---

### Edge Cases

- What happens when the file is missing required columns or contains blank rows?
- How does the system handle a candidate with multiple triggered rules?
- What happens when the same record is uploaded again in a future run?
- What happens when a registration date is missing, malformed, or not parseable?
- How does the system behave when a manual-review case is approved or rejected without a comment?
- What is the expected handling for duplicate rows within the same file?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST accept a single .xlsx file containing candidate registration records.
- **FR-002**: System MUST validate that all required columns exist before processing the file.
- **FR-003**: System MUST process all 100 records in the supplied file during a single run.
- **FR-004**: System MUST evaluate each record against business rules BR-01 through BR-05.
- **FR-005**: System MUST assign one final outcome per record: ELIGIBLE, MANUAL REVIEW, or INELIGIBLE.
- **FR-006**: System MUST apply the rule precedence INELIGIBLE > MANUAL REVIEW > ELIGIBLE when multiple rules apply.
- **FR-007**: System MUST retain all triggered rules for each record and show them to the user.
- **FR-008**: System MUST provide a business-readable explanation for each record outcome.
- **FR-009**: System MUST persist valid processed records in SQLite.
- **FR-010**: System MUST save invalid rows separately for review instead of silently dropping them.
- **FR-011**: System MUST show the processed results immediately after the upload and processing action completes.
- **FR-012**: System MUST allow the Registration Analyst to search for an individual record by identifier.
- **FR-013**: System MUST display candidate details, outcome, triggered rules, and reason for each record.
- **FR-014**: System MUST route MANUAL REVIEW records to a shared review queue.
- **FR-015**: System MUST allow the Operations Reviewer to approve or reject a manual-review case.
- **FR-016**: System MUST allow the Operations Reviewer to add a review comment when approving or rejecting a case.
- **FR-017**: System MUST preserve the original automated assessment even after a manual review decision is recorded.
- **FR-018**: System MUST support a minimal local-only user interface built with Streamlit.
- **FR-019**: System MUST use snake_case for database and model field names.
- **FR-020**: System MUST keep the Phase 1 scope focused on the supplied synthetic data file and local processing workflow.
- **FR-021**: System MUST provide simple local role-based access for the Registration Analyst and Operations Reviewer in the Phase 1 workflow.
- **FR-022**: System MUST store invalid rows in a separate review list or table so they can be inspected without blocking valid registrations from being processed.
- **FR-023**: The system MAY use LangGraph as a workflow orchestration layer for upload, validation, rule processing, persistence, and manual-review coordination; it MUST NOT be used to determine final eligibility or override the audit trail.
- **FR-024**: Any LangGraph-assisted explanation or workflow summary output MUST be clearly traceable to the underlying rule result and MUST not be treated as the authoritative eligibility decision.

### Key Entities *(include if feature involves data)*

- **Candidate Registration**: Represents a single candidate application record and includes the original supporting data, the computed outcome, and any triggered rules.
- **Outcome**: Represents the final disposition of a registration: ELIGIBLE, MANUAL REVIEW, or INELIGIBLE.
- **Triggered Rule**: Represents one or more business rules that were satisfied for a registration.
- **Review Decision**: Represents the human action taken for a manual-review case, including approval or rejection and the reviewer comment.
- **Invalid Record**: Represents a row that cannot be processed cleanly due to missing or malformed data and is stored for follow-up review.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: All 100 records in the supplied file are processed in a single workflow run.
- **SC-002**: Each processed record receives a clear final outcome and business-readable reason.
- **SC-003**: At least 95% of valid records are processed without manual intervention and classified automatically.
- **SC-004**: Reviewers can complete approval or rejection for manual-review records without re-processing the entire file.
- **SC-005**: The system retains complete traceability for original decisions and later reviewer decisions.
- **SC-006**: Invalid records are identified and stored separately for review without silently disappearing.
- **SC-007**: Analysts can locate candidate applications quickly and inspect the decision logic behind the result.

## Assumptions

- The supplied .xlsx file contains a header row and uses consistent column names matching the BRD data elements.
- The project is limited to Phase 1 and does not require enterprise integrations or production deployment.
- A single shared manual review queue is sufficient for the initial workflow.
- The system is intended for local use on a single environment with SQLite persistence.
- If a record contains unreadable or missing critical data, it is preserved in an invalid-record review list instead of failing the whole batch.
- The business rules are authoritative and must be implemented exactly as specified in the business requirements.
- The project does not require enterprise authentication, but it does require simple local role-based access for the Registration Analyst and Operations Reviewer at this stage.
- The shared manual review queue is limited to the current Phase 1 scope and does not require assignment or escalation rules beyond a single queue for all manual-review records.
- Duplicate records within the same file or across a re-upload are treated as a validation exception, not as valid repeated submissions; they are retained with traceability and are not silently overwritten.
- A reviewer decision on a manual-review case is only complete when the approval/rejection is recorded alongside a comment value, with blank input normalized to `No comment provided`.

## Business Rules Definition Contract

The following rule definitions are the authoritative implementation contract for the Phase 1 rule engine. These definitions are written in a form that can be implemented directly while remaining aligned with the project’s governing principle that final eligibility decisions are rule-driven, explainable, and auditable.

| Rule ID | Triggering condition | Outcome | Reason format | Precedence / notes |
|---|---|---|---|---|
| **BR-01** | Required source fields are missing, blank, or not parseable before evaluation begins. | **INVALID_RECORD** (not a candidate outcome; route to invalid-record review queue) | “Missing required data: {field_names}” | This is a data-quality guardrail and must be evaluated before business rules. It prevents invalid candidate data from being scored. |
| **BR-02** | Required field values are present but malformed or unusable for the rule engine (for example, a date field that cannot be parsed or a value outside an allowed format). | **INVALID_RECORD** | “Malformed value in {field_name}: {value}” | This rule is evaluated before the business outcome rules. Invalid rows are preserved for review rather than silently dropped. |
| **BR-03** | A hard exclusion or blocking condition is matched for the candidate based on the Phase 1 workbook contract. In this implementation, these conditions are: `Prerequisite Completed` is not `Yes`, `Identity Document Present` is not `Yes`, `Payment Status` is not `Paid`, `Duplicate Registration` is `Yes`, `Candidate ID` or `Application ID` is duplicated in the same run or repeated in a re-upload, or `Registration Date` is after `Registration Deadline`. | **INELIGIBLE** | “Ineligible: {business reason}” | This rule has highest outcome precedence. If any BR-03 condition is satisfied, the result must be INELIGIBLE even if a candidate would otherwise be eligible. |
| **BR-04** | The record passes validation and is not clearly ineligible, but contains an ambiguity or exception condition requiring human review. In this implementation, BR-04 includes records with conflicting but non-null values, borderline status interpretation, or a repeated candidate context that cannot be auto-resolved without human confirmation. This rule is only used for valid records; invalid records remain in the invalid-record queue. | **MANUAL REVIEW** | “Manual review required: {business reason}” | This rule applies when the record is not invalid and not clearly ineligible. It is lower precedence than INELIGIBLE but higher than ELIGIBLE. |
| **BR-05** | The record passes all mandatory validation and no blocking or exception conditions are matched. | **ELIGIBLE** | “Eligible: {business reason}” | This is the default pass condition. It applies only after all validation, exclusion, and manual-review logic has been checked. |

### Rule execution order

1. Validate required source fields and required value quality.
2. If validation fails, mark the row as invalid and stop further business evaluation.
3. Evaluate any hard exclusion conditions.
4. If no hard exclusion matches, evaluate exception/ambiguity conditions.
5. If no exception conditions match, apply the default eligible outcome.
6. Final outcome precedence is enforced as: INELIGIBLE > MANUAL REVIEW > ELIGIBLE.

### Required output from each evaluated record

Each processed candidate record MUST store:
- final outcome
- business-readable reason
- triggered rule IDs
- original raw row payload
- timestamp of evaluation
- review history, if applicable

This ensures traceability and makes the outcome auditable without relying on the workflow orchestration layer for decision authority.

## Input Schema Definition

The Excel input file MUST conform to an explicit source-column contract before the rule engine can evaluate any record. The source file is treated as the authoritative input contract for this Phase 1 feature. The implementation MUST validate the schema before computing outcomes.

### Required input contract

The source-of-truth workbook for Phase 1 is the file located at `C:\Users\YashMohan\Downloads\Phase_1_Candidate_Registration_Synthetic_Data_100.xlsx` and the authoritative source sheet is `Candidate_Data`.

| Source workbook column | Canonical field name | Required | Type | Validation rule | Notes |
|---|---|---|---|---|---|
| `Application ID` | `application_id` | Yes | string | non-empty; must be present in every row | Used for traceability and search |
| `Candidate ID` | `candidate_id` | Yes | string | non-empty; unique within the dataset unless duplicate policy says otherwise | Primary candidate identifier |
| `Candidate Name` | `candidate_name` | Yes | string | non-empty | Human-readable record label for analyst review |
| `Exam Level` | `exam_level` | Yes | string | non-empty; value must be recognized from the workbook vocabulary | Example values include `Level 1`, `Level 2` |
| `Prerequisite Completed` | `prerequisite_completed` | Yes | boolean-like string | normalized from accepted `Yes` / `No` values | Must be validated before outcome evaluation |
| `Registration Date` | `registration_date` | Yes | date | parseable as a valid Excel/Python date; normalize to ISO date | Used in validation and eligibility logic |
| `Registration Deadline` | `registration_deadline` | Yes | date | parseable as a valid date value; normalize to ISO date | Must be present and valid |
| `Identity Document Present` | `identity_document_present` | Yes | boolean-like string | normalized from accepted `Yes` / `No` values | Required evidence check |
| `Payment Status` | `payment_status` | Yes | string | must be present and match allowed source values | Example values include `Paid` |
| `Duplicate Registration` | `duplicate_registration` | Yes | boolean-like string | normalized from accepted `Yes` / `No` values | Used to identify duplicate or repeat-registration conditions |

### Additional validation rules

- The workbook MUST contain a header row and MUST include the `Candidate_Data` worksheet.
- All required columns MUST be present before processing begins.
- Empty rows MUST be skipped or flagged as invalid according to the invalid-data policy.
- Duplicate candidate identifiers MUST be detected and handled according to a documented duplicate policy.
- Any row missing a required column or containing a blank required field MUST be captured in the invalid-record queue.
- Date parsing MUST follow the workbook’s date values or a normalized conversion rule before business logic is applied.
- A repeated `Candidate ID` or `Application ID` within the same file or across a repeated upload is treated as a duplicate-registration data-quality exception and must be flagged before final outcome assignment.
- Any record that fails validation MUST not be treated as a final eligibility decision.
- The application MUST persist the original raw row data in JSON/text form for auditability and later explanation.
- The canonical internal field names MUST use snake_case even when the workbook uses human-readable column labels.

### Invalid-row policy

A row is invalid when any required field is missing, malformed, or not parseable. Invalid rows MUST be:
- stored separately from valid records,
- retained with the original raw payload,
- assigned a validation error summary,
- excluded from rule-based outcome generation until corrected or reprocessed.

### Manual-review classification policy

A record is manual review when it passes validation but matches a non-blocking exception condition. Manual-review records MUST:
- remain stored as a valid processed record,
- retain the automated outcome and triggered rules,
- remain visible in the shared review queue,
- allow a reviewer to approve or reject with a comment while preserving the original automated assessment,
- require a reviewer comment for a final approve/reject action; if the reviewer leaves the field blank, the system stores the literal value `No comment provided` to preserve traceability.

### Implementation contract summary

The following are the explicit Phase 1 implementation-ready items for this project:
- exact required column names and field types are defined by the `Candidate_Data` worksheet contract above,
- exact candidate identifier rules are based on the `Candidate ID` values in the source workbook,
- the BR-03 hard exclusion rule is defined as the blocking conditions listed in the table above,
- the BR-04 manual-review rule is defined as the non-invalid but ambiguous exception path listed above,
- and duplicate handling for repeated records is treated as a validation concern: duplicate `Candidate ID` and `Application ID` values are treated as a BR-03 blocking condition for the current run and are also recorded as a re-upload or repeated-record exception if they appear again in the local database.

This contract is intentionally explicit so the rule engine, database schema, and validation layer remain aligned and implementation-ready without silent assumptions.

## Requirements Completeness Review

The documentation is now complete for the project structure, the real source workbook contract, and the Phase 1 operational workflow. The following items are explicitly confirmed before implementation proceeds:

1. Exact BR-01 through BR-05 rule logic and precedence definitions are now recorded as the Phase 1 implementation contract.
2. The exact source-file contract is the workbook at `C:\Users\YashMohan\Downloads\Phase_1_Candidate_Registration_Synthetic_Data_100.xlsx`, worksheet `Candidate_Data`.
3. The final source of truth for valid vs. invalid candidate data is the dataset itself plus the validation layer, which stores invalid rows separately and never drops them silently.
4. The Reviewer comment policy is: a manual-review case must preserve the automated assessment and allow the reviewer to approve or reject it with a comment.
5. Duplicate records and re-upload scenarios are handled as a data-quality concern and must be validated before final outcome assignment.

These items are recorded in the implementation-ready specification and are sufficient to move forward without undocumented assumptions.

