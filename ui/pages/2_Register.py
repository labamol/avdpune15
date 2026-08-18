import sys
from pathlib import Path

import streamlit as st

# Streamlit runs page scripts from ui/pages, so add the repository root for shared imports.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from ui.components.candidate_view import render_candidate_dashboard
from ui.components.enterprise_theme import apply_enterprise_theme
from ui.http_client import request

apply_enterprise_theme("Exam Registration")

# If candidate is already logged in, render registration dashboard directly
if st.session_state.get("role") == "candidate" and st.session_state.get("access_token"):
    render_candidate_dashboard(st.session_state["access_token"])
    st.stop()

# If not signed in yet, directly present the Create New Candidate Account onboarding form
st.title("CFA Exam Registration")
st.caption("Create a new candidate account to register for the upcoming November 2026 CFA Exam window.")

with st.form("new_candidate_registration_form"):
    new_name = st.text_input("Full Name", placeholder="e.g. Jane Doe")
    new_country = st.text_input("Country", placeholder="e.g. United Kingdom")
    new_degree = st.radio(
        "Completed bachelor's degree or equivalent professional experience",
        [True, False],
        format_func=lambda value: "Yes (Meets Level I prerequisite)" if value else "No (Requires degree or equivalent)"
    )
    submit_sign = st.form_submit_button("Create Account & Continue to Registration")

if submit_sign:
    if not new_name.strip():
        st.error("Please enter your full name.")
    elif not new_country.strip():
        st.error("Please enter your country.")
    else:
        resp = request("POST", "/auth/signup", json={"name": new_name.strip(), "country": new_country.strip(), "degree_or_experience": new_degree})
        if resp.ok:
            data = resp.json()
            st.session_state.update(data)
            st.success(f"Candidate account created successfully! Your Candidate ID is {data.get('candidate_id')}.")
            st.rerun()
        else:
            st.error(f"Sign up error: {resp.text}")

st.info("Already have a Candidate ID? Click 'Login' in the navigation bar above to sign in directly.")
