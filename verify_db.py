import os
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

DB_PATH = Path(__file__).resolve().parent / "db" / "candidate_eligibility.db"
print("DB_EXISTS", DB_PATH.exists())
conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()
print("TABLES", cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall())
for table in ["candidate_registration", "assessment_result", "triggered_rule", "review_decision", "invalid_record"]:
    try:
        count = cur.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"{table}_COUNT", count)
    except Exception as exc:
        print(f"{table}_ERROR", exc)
print("SAMPLE_ROWS", cur.execute("SELECT application_id, candidate_id, candidate_name, exam_level, outcome, reason FROM candidate_registration c JOIN assessment_result a ON a.candidate_registration_id = c.id LIMIT 5").fetchall())
conn.close()
