import pandas as pd

path = r"C:\Users\YashMohan\Downloads\Phase_1_Candidate_Registration_Synthetic_Data_100.xlsx"
df = pd.read_excel(path, sheet_name="Candidate_Data")
print(df.columns.tolist())
print(df.head(3).to_dict(orient="records"))
print("Prereq unique", df["Prerequisite Completed"].dropna().unique()[:10].tolist())
print("Identity unique", df["Identity Document Present"].dropna().unique()[:10].tolist())
print("Payment unique", df["Payment Status"].dropna().unique()[:10].tolist())
print("Duplicate flag unique", df["Duplicate Registration"].dropna().unique()[:10].tolist())
print("Exam unique", df["Exam Level"].dropna().unique()[:10].tolist())
