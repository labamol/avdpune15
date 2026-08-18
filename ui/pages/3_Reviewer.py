import sys
from pathlib import Path

import streamlit as st

# Streamlit runs page scripts from ui/pages, so add the repository root for shared imports.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from ui.components.badges import REASON_LABELS, decision_banner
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
            candidate = data["candidate"]
            registration_request = data.get("registration_request")
            decision = data["decision"]
            st.subheader("Candidate profile")
            profile_columns = st.columns(4)
            profile_columns[0].metric("Candidate ID", candidate["candidate_id"])
            profile_columns[1].metric("Name", candidate["name"])
            profile_columns[2].metric("Country", candidate["country"])
            profile_columns[3].metric("Degree or experience", "Yes" if candidate["degree_or_experience"] else "No")

            st.subheader("Eligibility assessment")
            st.markdown(decision_banner(decision), unsafe_allow_html=True)
            if decision["reason_codes"] == ["ELIGIBLE"]:
                level = registration_request["requested_level"] if registration_request else "the requested level"
                st.success(f"Eligible for {level}. The candidate meets the current eligibility rules.")
            else:
                st.warning("Review the following rule results before proceeding:")
                for code in decision["reason_codes"]:
                    st.write(f"- {REASON_LABELS.get(code, code.replace('_', ' ').title())}")

            if registration_request:
                request_columns = st.columns(2)
                request_columns[0].metric("Requested level", registration_request["requested_level"])
                request_columns[1].metric("Exam window", registration_request["exam_window"])

            fee_columns = st.columns(4)
            fee_columns[0].metric("Fee tier", decision["fee_tier"].replace("_", " ").title())
            fee_columns[1].metric("Base fee", f"${float(decision['base_fee']):,.2f}")
            fee_columns[2].metric("Discounts", f"${sum(float(item['amount']) for item in decision['discounts']):,.2f}")
            fee_columns[3].metric("Final fee", f"${float(decision['final_fee']):,.2f}")

            if data["attempt_history"]:
                st.subheader("Attempt history")
                st.dataframe(data["attempt_history"], use_container_width=True, hide_index=True)
            else:
                st.info("No previous exam attempts are recorded.")
            if decision["assumptions_applied"]:
                with st.expander("Rules and assumptions applied"):
                    for assumption in decision["assumptions_applied"]:
                        st.write(f"- {assumption}")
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
