# Candidate Eligibility Workflow

A transparent, local-first decision support platform for evaluating candidate registration eligibility from Excel data.

## Executive Summary

This project was designed to solve a practical operational challenge: processing candidate registration information quickly, consistently, and transparently while reducing manual review effort. It ingests registration data from an Excel workbook, validates required fields, applies business rules, and produces a clear eligibility outcome.

The solution combines a simple user interface with a rule-based decision engine, so the final conclusions remain explainable, auditable, and easy to review by operations teams.

## Why this project matters

In many candidate onboarding or admissions workflows, teams still rely on spreadsheets and manual decisions. That creates:

- inconsistent evaluation outcomes
- slow turnaround time
- weak auditability
- unclear reasons for rejection or review

This application addresses that by turning the process into a structured, explainable, and traceable workflow.

## Key capabilities

- Excel workbook upload and validation
- schema-level verification for required columns
- candidate-level eligibility evaluation
- ineligible outcome with clear business reason
- manual review tracking for ambiguous cases
- local SQLite persistence for auditability
- analyst view for searching and reviewing outcomes
- dashboard summary for operational visibility

## Business value

The platform helps teams:

- reduce decision-making delays
- standardize candidate screening
- ensure every outcome is explainable
- support operational review and audit needs
- enable a future-ready foundation for more automation

## Solution architecture

The project is intentionally simple and effective:

- Data ingestion: Excel file upload
- Validation: required column and field checks
- Business evaluation: deterministic rule engine
- Persistence: SQLite database
- Reporting: Streamlit dashboard and analyst interface
- Governance: audit trail and decision history

## Workflow overview

1. A candidate registration workbook is uploaded.
2. The file is validated for required fields and sheet structure.
3. Each record is normalized and evaluated.
4. The system stores the candidate record and the automated decision.
5. The analyst can search by candidate or application ID.
6. Outcomes are displayed as eligible, ineligible, or manual review.

## Outcome model

The workflow classifies candidates into three result states:

- Eligible: all required checks pass
- Ineligible: one or more business criteria fail
- Manual review: case requires human review or remains ambiguous

This structure keeps decision-making both clear and controlled.

## Rule logic

The engine evaluates conditions such as:

- prerequisite not completed
- identity document missing
- payment not received
- duplicate registration flag
- registration date after deadline

The design deliberately keeps the decision engine authoritative and explainable rather than relying on opaque AI-based classification.

## User experience

The interface is built with Streamlit to provide a simple and approachable experience for both technical and non-technical users.

It supports:

- upload of registration workbooks
- dashboard summaries
- analyst search and review
- transparent outcome explanations

## Technical stack

- Python 3.11+
- Streamlit
- pandas
- openpyxl
- SQLite
- pytest

## Project structure

- `src/app/` - application logic and UI
- `src/app/services/` - validation and rule evaluation logic
- `src/app/ui/` - analyst and reviewer views
- `db/` - database schema and persisted data
- `tests/` - regression and validation coverage
- `specs/` - planning and requirements documentation
- `requirements.txt` - dependencies

## Local setup

1. Create a virtual environment:

   ```bash
   python -m venv .venv
   .\.venv\Scripts\activate
   ```

2. Install project dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Install the package in editable mode:

   ```bash
   pip install -e .
   ```

## Run the application

From the project root:

```bash
.\.venv\Scripts\python.exe -m streamlit run src/app/main.py --server.address 127.0.0.1 --server.port 8501
```

Then open the Streamlit URL shown in the terminal.

## Input workbook format

The app expects a workbook with the sheet name `Candidate_Data` and these columns:

- Application ID
- Candidate ID
- Candidate Name
- Exam Level
- Prerequisite Completed
- Registration Date
- Registration Deadline
- Identity Document Present
- Payment Status
- Duplicate Registration

## Test execution

Run the project test suite with:

```bash
.\.venv\Scripts\pytest.exe -q
```

## Example usage scenarios

- A registration team uploads a batch of applications.
- The app evaluates each record automatically.
- Ineligible candidates are identified with reasons.
- Manual-review records are flagged for intervention.
- Analysts can inspect and explain each result quickly.

## Project goals

This project was built to demonstrate that operational decision support can be:

- fast
- explainable
- auditable
- scalable over time
- easy to understand by non-technical stakeholders

## Future roadmap

Potential future improvements include:

- role-based reviewer workflows
- richer analytics dashboards
- export of evaluation summaries
- expanded rule configuration without changing the application core
- optional workflow orchestration for more advanced operational automation

## Git

Create a feature branch from main:

```bash
git checkout -b feature/your-branch-name
```

Push the branch to GitHub:

```bash
git push -u origin feature/your-branch-name
```

## Final note

This project is a working example of how a structured, rule-based intake and evaluation workflow can modernize a repetitive manual process while staying clear, fair, and easy to explain to both technical and non-technical stakeholders.

