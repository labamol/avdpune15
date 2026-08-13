# Data Model

## Overview

The data model is intentionally simple and local-first. It supports three primary operations: processing input rows, storing automated eligibility outcomes, and allowing human review of exception cases.

## Core Entities

### candidate_registration
Represents a single registration record from the input Excel file.

| Field | Type | Notes |
|---|---|---|
| id | integer | primary key |
| source_row_number | integer | original row number in the uploaded file |
| application_id | text | mapped from workbook `Application ID` |
| candidate_id | text | mapped from workbook `Candidate ID` |
| candidate_name | text | mapped from workbook `Candidate Name` |
| exam_level | text | mapped from workbook `Exam Level` |
| prerequisite_completed | text | normalized `Yes` / `No` value |
| registration_date | text | normalized ISO date from workbook `Registration Date` |
| registration_deadline | text | normalized ISO date from workbook `Registration Deadline` |
| identity_document_present | text | normalized `Yes` / `No` value |
| payment_status | text | mapped from workbook `Payment Status` |
| duplicate_registration | text | normalized `Yes` / `No` value |
| raw_payload | text | JSON or serialized original row content |
| created_at | text | timestamp from processing |
| processed_at | text | timestamp when evaluation completed |

### assessment_result
Stores the computed outcome for a valid registration record.

| Field | Type | Notes |
|---|---|---|
| id | integer | primary key |
| candidate_registration_id | integer | FK to candidate_registration |
| outcome | text | ELIGIBLE, MANUAL REVIEW, or INELIGIBLE |
| reason | text | business-readable explanation |
| rule_priority | integer | precedence rank for the final outcome |
| created_at | text | timestamp |

### triggered_rule
Stores each business rule that matched for a given result.

| Field | Type | Notes |
|---|---|---|
| id | integer | primary key |
| assessment_result_id | integer | FK to assessment_result |
| rule_code | text | e.g., BR-01 |
| rule_description | text | human-readable business rule |
| matched_value | text | optional raw value that triggered the rule |

### review_decision
Stores the outcome of a manual-review decision by an operations reviewer.

| Field | Type | Notes |
|---|---|---|
| id | integer | primary key |
| assessment_result_id | integer | FK to assessment_result |
| reviewer_role | text | analyst or reviewer context |
| reviewer_name | text | reviewer identity if available |
| decision | text | APPROVE or REJECT |
| comment | text | reviewer comment |
| reviewed_at | text | timestamp |

### invalid_record
Stores rows with missing, malformed, or unexpected values that cannot be processed cleanly.

| Field | Type | Notes |
|---|---|---|
| id | integer | primary key |
| source_row_number | integer | row number from source file |
| raw_payload | text | serialized invalid row |
| validation_errors | text | list or JSON error summary |
| created_at | text | timestamp |

## Relationships

- One candidate_registration may map to exactly one assessment_result.
- One assessment_result may have many triggered_rule rows.
- One assessment_result may optionally have zero or one review_decision.
- One invalid_record is independent and is not processed like a valid candidate.

## Data Quality Rules

- Database fields and model names use snake_case.
- All required columns must be validated before business-rule evaluation.
- Invalid rows must be retained in invalid_record instead of silently dropping.
- Manual review cases must retain the automated assessment as historical context.

## Storage Notes

SQLite is used as the local persistence layer. Schema versioning and table creation should be handled using a migration-friendly or bootstrap SQL file in the project.
