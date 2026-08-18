import sys
from pathlib import Path

import streamlit as st

# Streamlit runs page scripts from ui/pages, so add the repository root for shared imports.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from ui.components.candidate_view import render_candidate_dashboard
from ui.components.enterprise_theme import apply_enterprise_theme
from ui.http_client import request

apply_enterprise_theme("Candidate Portal")

# If candidate is already logged in, show candidate details and registration status directly
if st.session_state.get("role") == "candidate" and st.session_state.get("access_token"):
    render_candidate_dashboard(st.session_state["access_token"])
    st.stop()

# If reviewer is logged in, show reviewer status
if st.session_state.get("role") == "staff":
    st.success("Signed in as Reviewer (Staff)")
    col1, col2 = st.columns(2)
    with col1:
        st.info("Navigate to Reviewer or Batch Summary in the top navigation bar to review candidates.")
    with col2:
        if st.button("Sign out"):
            st.session_state.clear()
            st.rerun()
    st.stop()

st.title("CFA Exam Portal - Candidate Access")
st.caption("Sign in with an existing candidate ID or register for a new candidate account.")

tab_login, tab_signup, tab_staff = st.tabs(["Candidate Sign In", "Create Candidate Account", "Reviewer Login"])

with tab_login:
    st.caption("Enter an existing Candidate ID (e.g., C0001, C0351, or numeric ID like 1) to sign in.")
    with st.form("login_form"):
        candidate_id = st.text_input("Candidate ID", placeholder="e.g. C0001 or 1")
        submit_login = st.form_submit_button("Sign In")

    if submit_login:
        if not candidate_id.strip():
            st.error("Please enter your Candidate ID.")
        else:
            response = request("POST", "/auth/login", json={"candidate_id": candidate_id.strip()})
            if response.ok:
                data = response.json()
                st.session_state.update(data)
                st.rerun()
            else:
                st.error("Candidate not found. Please check your ID or create an account in 'Create Candidate Account'.")

with tab_signup:
    st.caption("Register as a new candidate to receive your official Candidate ID.")
    with st.form("signup_form"):
        name = st.text_input("Full Name", placeholder="e.g. John Doe")
        country = st.text_input("Country", placeholder="e.g. United States")
        degree = st.radio(
            "Completed bachelor's degree or equivalent professional experience",
            [True, False],
            format_func=lambda value: "Yes (Meets Level I prerequisite)" if value else "No (Requires degree or equivalent)"
        )
        submit_signup = st.form_submit_button("Create Account & Continue")

    if submit_signup:
        if not name.strip():
            st.error("Please enter your full name.")
        elif not country.strip():
            st.error("Please enter your country.")
        else:
            response = request("POST", "/auth/signup", json={"name": name.strip(), "country": country.strip(), "degree_or_experience": degree})
            if response.ok:
                data = response.json()
                st.session_state.update(data)
                st.success(f"Account created successfully. Your Candidate ID is {data.get('candidate_id')}.")
                st.rerun()
            else:
                st.error(f"Registration failed: {response.text}")

with tab_staff:
    st.caption("Staff and Reviewer credentials (default: reviewer / reviewer)")
    with st.form("reviewer_login_form"):
        username = st.text_input("Username", value="reviewer")
        password = st.text_input("Password", value="reviewer", type="password")
        submit_staff = st.form_submit_button("Sign In as Reviewer")

    if submit_staff:
        response = request("POST", "/auth/staff/login", json={"username": username, "password": password})
        if response.ok:
            st.session_state.update(response.json())
            st.rerun()
        else:
            st.error("Invalid reviewer credentials.")