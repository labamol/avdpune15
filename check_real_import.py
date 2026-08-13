import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from app.services.file_processor import process_workbook

workbook_path = r"C:\Users\YashMohan\Downloads\Phase_1_Candidate_Registration_Synthetic_Data_100.xlsx"
print("WORKBOOK_EXISTS", os.path.exists(workbook_path))
if os.path.exists(workbook_path):
    result = process_workbook(workbook_path, os.path.basename(workbook_path), "Candidate_Data")
    print("RESULT", result)
