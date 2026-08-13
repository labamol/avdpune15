"""Analyst-facing workflow view."""

from __future__ import annotations

import streamlit as st

from app.services.review_service import get_record_detail


def render_search_panel() -> None:
    st.subheader("Search processed records")
    candidate_id = st.text_input("Candidate ID")
    application_id = st.text_input("Application ID")
    if st.button("Search"):
        record = get_record_detail(candidate_id=candidate_id or None, application_id=application_id or None)
        if record:
            candidate_name = record.get("candidate_name") or "Unknown candidate"
            outcome = record.get("outcome") or "UNKNOWN"
            reason = record.get("reason") or "No reason provided."

            st.markdown(f"### Candidate: {candidate_name}")
            st.write(f"Eligibility outcome: {outcome}")
            if outcome in {"INELIGIBLE", "MANUAL REVIEW"}:
                st.write(f"Reason: {reason}")
        else:
            st.info("No matching record found.")


def render_analyst_view() -> None:
    st.subheader("Registration Analyst")
    st.caption("Inspect processed outcomes and review explainability details for each candidate.")
    render_search_panel()
