import io

import pandas as pd

from app.db import initialize_database
from app.config import DB_PATH
from app.services.file_processor import detect_duplicate_record_keys, process_workbook


def setup_db():
    if DB_PATH.exists():
        DB_PATH.unlink()
    initialize_database()


def test_process_workbook_handles_valid_and_invalid_rows():
    setup_db()
    df = pd.DataFrame(
        [
            {
                "Application ID": "APP-100",
                "Candidate ID": "CAND-100",
                "Candidate Name": "Valid Candidate",
                "Exam Level": "Level 1",
                "Prerequisite Completed": "Yes",
                "Registration Date": "2026-01-01",
                "Registration Deadline": "2026-02-01",
                "Identity Document Present": "Yes",
                "Payment Status": "Paid",
                "Duplicate Registration": "No",
            },
            {
                "Application ID": "APP-101",
                "Candidate ID": "CAND-101",
                "Candidate Name": "",
                "Exam Level": "Level 1",
                "Prerequisite Completed": "Yes",
                "Registration Date": "2026-01-02",
                "Registration Deadline": "2026-02-01",
                "Identity Document Present": "Yes",
                "Payment Status": "Paid",
                "Duplicate Registration": "No",
            },
        ]
    )

    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Candidate_Data", index=False)
    buffer.seek(0)

    result = process_workbook(buffer, "synthetic.xlsx", "Candidate_Data")
    assert result["processed_count"] == 1
    assert result["invalid_count"] == 1


def test_detect_duplicate_record_keys_only_flags_real_duplicates():
    df = pd.DataFrame(
        [
            {
                "Application ID": "APP-200",
                "Candidate ID": "CAND-200",
                "Candidate Name": "Alpha",
                "Exam Level": "Level 1",
                "Prerequisite Completed": "Yes",
                "Registration Date": "2026-01-01",
                "Registration Deadline": "2026-02-01",
                "Identity Document Present": "Yes",
                "Payment Status": "Paid",
                "Duplicate Registration": "No",
            },
            {
                "Application ID": "APP-201",
                "Candidate ID": "CAND-201",
                "Candidate Name": "Beta",
                "Exam Level": "Level 1",
                "Prerequisite Completed": "Yes",
                "Registration Date": "2026-01-02",
                "Registration Deadline": "2026-02-01",
                "Identity Document Present": "Yes",
                "Payment Status": "Paid",
                "Duplicate Registration": "No",
            },
        ]
    )

    assert detect_duplicate_record_keys(df) == set()
