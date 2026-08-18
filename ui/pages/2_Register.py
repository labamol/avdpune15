import sys
from pathlib import Path

import streamlit as st

# Streamlit runs page scripts from ui/pages, so add the repository root for shared imports.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from ui.components.badges import decision_banner, reason_code_badge
from ui.http_client import request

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
    response = request("POST", "/registrations", token=st.session_state["access_token"], json={"requested_level": level, "waiver_code": waiver or None})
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
