import sys
from pathlib import Path

import streamlit as st

# Streamlit runs page scripts from ui/pages, so add the repository root for shared imports.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from ui.components.badges import decision_banner, reason_code_badge
from ui.http_client import request

if st.session_state.get("role") != "staff":
    st.warning("Please sign in as staff.")
    st.stop()
lookup_tab, chat_tab = st.tabs(["Candidate Lookup", "Talk to Data"])
with lookup_tab:
    candidate_id = st.text_input("Candidate ID")
    if st.button("Find candidate") and candidate_id:
        response = request("GET", f"/reviewer/candidates/{candidate_id}", token=st.session_state["access_token"])
        if response.ok:
            data = response.json()
            st.session_state["candidate_focus_id"] = candidate_id
            st.json(data["candidate"])
            st.dataframe(data["attempt_history"])
            st.markdown(decision_banner(data["decision"]), unsafe_allow_html=True)
            for code in data["decision"]["reason_codes"]:
                st.markdown(reason_code_badge(code), unsafe_allow_html=True)
        elif response.status_code == 404:
            st.info("Candidate not found.")
        else:
            st.error(response.text)
with chat_tab:
    question = st.chat_input("Ask about the candidate or dataset")
    if question:
        response = request("POST", "/reviewer/talk-to-data", token=st.session_state["access_token"], json={"question": question, "session_id": st.session_state.get("talk_session_id"), "candidate_focus_id": st.session_state.get("candidate_focus_id")})
        if response.ok:
            payload = response.json()
            st.session_state["talk_session_id"] = payload["session_id"]
            st.chat_message("assistant").write(payload["answer"])
        else:
            st.warning("Assistant unavailable or request rejected.")
    if st.button("Reset conversation") and st.session_state.get("talk_session_id"):
        request("POST", "/reviewer/talk-to-data/reset", token=st.session_state["access_token"], json={"session_id": st.session_state["talk_session_id"]})
        st.session_state.pop("talk_session_id", None)
