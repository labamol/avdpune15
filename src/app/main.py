"""Streamlit app entrypoint for the candidate registration eligibility workflow."""

from __future__ import annotations

import sqlite3

import streamlit as st

from app.config import DB_PATH, SOURCE_WORKBOOK_PATH, SOURCE_SHEET_NAME
from app.db import get_connection, initialize_database
from app.services.file_processor import process_workbook
from app.ui.analyst_view import render_analyst_view
from app.ui.reviewer_view import render_reviewer_view
from app.ui.summary_view import render_dashboard_summary


st.set_page_config(page_title="Candidate Eligibility", layout="wide")


def get_summary_metrics() -> dict:
    conn = get_connection()
    try:
        eligible = conn.execute("SELECT COUNT(*) FROM assessment_result WHERE outcome = 'ELIGIBLE'").fetchone()[0]
        manual_review = conn.execute("SELECT COUNT(*) FROM assessment_result WHERE outcome = 'MANUAL REVIEW'").fetchone()[0]
        ineligible = conn.execute("SELECT COUNT(*) FROM assessment_result WHERE outcome = 'INELIGIBLE'").fetchone()[0]
        return {"eligible": eligible, "manual_review": manual_review, "ineligible": ineligible}
    finally:
        conn.close()


def reset_database_for_new_run() -> None:
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute("PRAGMA foreign_keys = OFF")
        for table in [
            "review_decision",
            "triggered_rule",
            "assessment_result",
            "candidate_registration",
            "invalid_record",
        ]:
            conn.execute(f"DELETE FROM {table}")
            conn.execute(f"DELETE FROM sqlite_sequence WHERE name = '{table}'")
        conn.execute("PRAGMA foreign_keys = ON")
        conn.commit()
    finally:
        conn.close()

    initialize_database()


def main() -> None:
    initialize_database()
    st.title("Candidate Registration Eligibility")
    st.caption("Local-first rule-driven processing for the Phase 1 candidate workflow")

    summary = None
    tab_upload, tab_analyst, tab_reviewer = st.tabs(["Upload", "Analyst", "Reviewer"])

    with tab_upload:
        uploaded_file = st.file_uploader("Upload candidate registration workbook", type=["xlsx", "xls"])
        if uploaded_file is not None:
            reset_database_for_new_run()
            data = process_workbook(uploaded_file, uploaded_file.name, SOURCE_SHEET_NAME)
            summary = get_summary_metrics()
            render_dashboard_summary(summary)
            st.success(f"Processed {data['processed_count']} records")
            st.info(f"Uploaded file: {data['file_name']}")

        if st.button("Use default workbook"):
            reset_database_for_new_run()
            data = process_workbook(SOURCE_WORKBOOK_PATH, SOURCE_WORKBOOK_PATH.name, SOURCE_SHEET_NAME)
            summary = get_summary_metrics()
            render_dashboard_summary(summary)
            st.success(f"Processed {data['processed_count']} records")
            st.info(f"Uploaded file: {data['file_name']}")

    with tab_analyst:
        render_analyst_view()

    with tab_reviewer:
        render_reviewer_view()


if __name__ == "__main__":
    main()
