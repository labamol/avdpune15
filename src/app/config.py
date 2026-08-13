"""Configuration values for the candidate registration eligibility app."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "db" / "candidate_eligibility.db"
SOURCE_WORKBOOK_PATH = Path(r"C:\Users\YashMohan\Downloads\Phase_1_Candidate_Registration_Synthetic_Data_100.xlsx")
SOURCE_SHEET_NAME = "Candidate_Data"
REQUIRED_COLUMNS = [
    "Application ID",
    "Candidate ID",
    "Candidate Name",
    "Exam Level",
    "Prerequisite Completed",
    "Registration Date",
    "Registration Deadline",
    "Identity Document Present",
    "Payment Status",
    "Duplicate Registration",
]
