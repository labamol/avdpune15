"""Summary rendering helpers for the eligibility app."""

import streamlit as st


def render_dashboard_summary(summary: dict) -> None:
    st.subheader("Summary")
    cols = st.columns(3)
    cols[0].metric("Eligible", summary.get("eligible", 0))
    cols[1].metric("Manual review", summary.get("manual_review", 0))
    cols[2].metric("Ineligible", summary.get("ineligible", 0))
