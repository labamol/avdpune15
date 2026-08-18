import sys
from pathlib import Path

import streamlit as st

# Streamlit runs page scripts from ui/pages, so add the repository root for shared imports.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from ui.http_client import request
tab_login, tab_signup, tab_staff = st.tabs(["Log In", "Create Account", "Reviewer Login"])
with tab_login:
    with st.form("login"):
        candidate_id = st.text_input("Candidate ID")
        if st.form_submit_button("Log in"):
            response = request("POST", "/auth/login", json={"candidate_id": candidate_id})
            if response.ok:
                st.session_state.update(response.json())
                st.success("Signed in")
            else:
                st.error("Invalid credentials")
with tab_signup:
    with st.form("signup"):
        name = st.text_input("Name")
        country = st.text_input("Country")
        degree = st.radio("Degree or equivalent experience", [True, False], format_func=lambda value: "Yes" if value else "No")
        if st.form_submit_button("Create account"):
            response = request("POST", "/auth/signup", json={"name": name, "country": country, "degree_or_experience": degree})
            if response.ok:
                st.session_state.update(response.json())
                st.success("Account created")
            else:
                st.error(response.text)
with tab_staff:
    with st.form("reviewer_login"):
        username = st.text_input("Username", value="reviewer")
        password = st.text_input("Password", value="reviewer", type="password")
        if st.form_submit_button("Log in"):
            response = request("POST", "/auth/staff/login", json={"username": username, "password": password})
            if response.ok:
                st.session_state.update(response.json())
                st.success("Signed in as reviewer")
            else:
                st.error("Invalid reviewer credentials")