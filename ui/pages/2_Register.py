import os
import requests
import streamlit as st

from ui.components.badges import decision_banner, reason_code_badge

api = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
if st.session_state.get("role") != "candidate":
    st.warning("Please sign in as a candidate.")
    st.stop()
headers = {"Authorization": f"Bearer {st.session_state['access_token']}"}
st.title("Register for an Exam")
with st.form("registration"):
    level = st.selectbox("Exam level", ["Level I", "Level II", "Level III"])
    waiver = st.text_input("Waiver code", disabled=True, help="New candidates do not receive waiver codes.")
    submitted = st.form_submit_button("Submit registration")
if submitted:
    response = requests.post(f"{api}/registrations", headers=headers, json={"requested_level": level, "waiver_code": waiver or None})
    if response.ok:
        result = response.json()
        st.markdown(decision_banner(result), unsafe_allow_html=True)
        for code in result["reason_codes"]:
            st.markdown(reason_code_badge(code), unsafe_allow_html=True)
        if result["decision"] == "eligible":
            st.metric("Final fee", f"${result['final_fee']:.2f}")
    else:
        st.error(response.text)
if st.button("Start over"):
    for key in ("last_result",):
        st.session_state.pop(key, None)
