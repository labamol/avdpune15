import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / 'src'))

from app.config import DB_PATH, SOURCE_WORKBOOK_PATH, SOURCE_SHEET_NAME
from app.db import initialize_database
from app.services.file_processor import process_workbook

if DB_PATH.exists():
    DB_PATH.unlink()
initialize_database()
result = process_workbook(SOURCE_WORKBOOK_PATH, SOURCE_WORKBOOK_PATH.name, SOURCE_SHEET_NAME)
print('RESULT', result)
conn = sqlite3.connect(DB_PATH)
print('ASSESSMENT_COUNTS', conn.execute('SELECT outcome, COUNT(*) FROM assessment_result GROUP BY outcome ORDER BY outcome').fetchall())
print('TOTAL_CANDIDATES', conn.execute('SELECT COUNT(*) FROM candidate_registration').fetchone()[0])
print('FIRST_RECORDS', conn.execute('SELECT c.application_id, c.candidate_id, a.outcome, a.reason FROM candidate_registration c JOIN assessment_result a ON a.candidate_registration_id = c.id ORDER BY c.id LIMIT 10').fetchall())
conn.close()
