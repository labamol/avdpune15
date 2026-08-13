# Quickstart

## Local Setup

1. Create a virtual environment.
   - python -m venv .venv
2. Activate the environment.
   - Windows PowerShell: .\.venv\Scripts\Activate.ps1
3. Install the required packages.
   - pip install streamlit pandas openpyxl pytest
4. Ensure the project root contains the application package and SQLite database folder.
5. Use the source workbook at `C:\Users\YashMohan\Downloads\Phase_1_Candidate_Registration_Synthetic_Data_100.xlsx` as the Phase 1 input file.

## Source Workbook Contract

The implementation expects the `Candidate_Data` worksheet in the source workbook. The required columns are:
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

All values must be validated before the rule engine runs. Invalid rows must be stored separately and never silently dropped.

## Run the Application

From the project root:

- streamlit run app/main.py

## Typical Workflow

1. Upload the provided Excel file with candidate registrations.
2. Confirm the required workbook columns are present in the `Candidate_Data` worksheet.
3. Start the processing action.
4. Review the summary of ELIGIBLE, MANUAL REVIEW, and INELIGIBLE outcomes.
5. Inspect individual records and their triggered rules.
6. Open the manual review queue for exception cases.
7. Approve or reject a record with a reviewer comment while preserving the original automated assessment.
8. Use the LangGraph orchestration layer for workflow coordination and explanation support only; final eligibility remains rule-driven, persisted, and auditable.

## Decision Rule Summary

The Phase 1 rule flow is:
1. Validate workbook schema and required values.
2. Mark invalid rows separately if required data is missing or malformed.
3. Apply hard exclusion logic (BR-03): prerequisite not complete, identity proof missing, payment not complete, duplicate registration flag, or registration date after deadline.
4. Apply manual-review logic (BR-04): record passes validation but still needs human review because of ambiguity or exception conditions.
5. Default to ELIGIBLE (BR-05) only when validation succeeds and no exclusion or exception is triggered.

## Validation

Run the automated test suite:

- pytest

## Expected Result

- Valid registrations are stored in SQLite.
- Invalid rows are stored in a separate collection for inspection.
- Each candidate has a clear business-readable explanation.
- Manual-review records remain traceable and reviewable.
