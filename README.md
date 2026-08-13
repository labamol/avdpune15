# Candidate Eligibility Workflow

A local-first Python application for processing candidate registration workbooks and evaluating eligibility using a deterministic rule engine.

## Overview

This project ingests an Excel workbook, validates the required fields, stores candidate records in SQLite, evaluates eligibility against a rule set, and presents the results through a Streamlit dashboard.

The application is intentionally rule-driven and auditable:
- valid records are marked as eligible or ineligible
- ineligible cases include a clear reason
- manual review outcomes are surfaced separately
- the workbook import and evaluation logic remain deterministic

## Tech Stack

- Python 3.11+
- Streamlit
- pandas
- openpyxl
- SQLite
- pytest

## Project Structure

- `src/app/` - application code
- `db/` - SQLite database and schema
- `tests/` - automated validation tests
- `specs/` - project specification and planning docs
- `requirements.txt` - Python dependencies

## Setup

1. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   .\.venv\Scripts\activate
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Install the project in editable mode:

   ```bash
   pip install -e .
   ```

## Run the app

From the project root:

```bash
.\.venv\Scripts\python.exe -m streamlit run src/app/main.py --server.address 127.0.0.1 --server.port 8501
```

Then open the Streamlit URL shown in the terminal.

## Workbook input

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

## Validation and rules

The workflow currently evaluates records using deterministic eligibility checks such as:
- prerequisite completion
- identity document presence
- payment status
- duplicate flag
- registration date vs deadline

Eligible records are shown without a reason field in the analyst view. Ineligible and manual-review records display the rule-based explanation.

## Testing

Run the test suite with:

```bash
.\.venv\Scripts\pytest.exe -q
```

## Git

Create a feature branch from main:

```bash
git checkout -b feature/your-branch-name
```

Then push it to GitHub:

```bash
git push -u origin feature/your-branch-name
```
