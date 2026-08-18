import streamlit as st

from ui.http_client import request
tab_login, tab_signup, tab_staff = st.tabs(["Log In", "Create Account", "Staff Login"])
with tab_login:
    with st.form("login"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Log in"):
            response = request("POST", "/auth/login", json={"email": email, "password": password})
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
        email = st.text_input("Email", key="signup_email")
        password = st.text_input("Password", type="password", key="signup_password")
        if st.form_submit_button("Create account"):
            response = request("POST", "/auth/signup", json={"name": name, "country": country, "degree_or_experience": degree, "email": email, "password": password})
            if response.ok:
                st.session_state.update(response.json())
                st.success("Account created")
            else:
                st.error(response.text)
with tab_staff:
    st.info("Staff accounts are seeded for the exercise.")