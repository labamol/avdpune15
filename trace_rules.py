import pandas as pd
from app.services.rule_engine import evaluate_record

path = r"C:\Users\YashMohan\Downloads\Phase_1_Candidate_Registration_Synthetic_Data_100.xlsx"
df = pd.read_excel(path, sheet_name="Candidate_Data")
for _, row in df.head(10).iterrows():
    record = {k: (None if pd.isna(v) else str(v)) for k, v in row.items()}
    print(row["Application ID"], row["Candidate ID"], evaluate_record(record))
