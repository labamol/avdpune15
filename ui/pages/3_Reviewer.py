import sys
from pathlib import Path

import pandas as pd
import streamlit as st

# Streamlit runs page scripts from ui/pages, so add the repository root for shared imports.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from ui.components.badges import REASON_LABELS, decision_banner
from ui.components.enterprise_theme import apply_enterprise_theme
from ui.http_client import request

apply_enterprise_theme("Reviewer Portal")

if st.session_state.get("role") != "staff" or not st.session_state.get("access_token"):
    st.title("CFA Exam Reviewer Portal")
    st.caption("Please sign in with reviewer credentials to access administrative tools and dataset intelligence.")
    with st.form("reviewer_auth_form"):
        username = st.text_input("Username", value="reviewer")
        password = st.text_input("Password", value="reviewer", type="password")
        submit_auth = st.form_submit_button("Sign In as Reviewer")

    if submit_auth:
        response = request("POST", "/auth/staff/login", json={"username": username, "password": password})
        if response.ok:
            st.session_state.update(response.json())
            st.rerun()
        else:
            st.error("Invalid reviewer credentials.")
    st.stop()

token = st.session_state["access_token"]

# Top Header
head_col1, head_col2 = st.columns([5, 1])
with head_col1:
    st.title("CFA Exam Reviewer Portal")
with head_col2:
    if st.button("Sign out", use_container_width=True):
        st.session_state.clear()
        st.rerun()

st.caption("Enterprise Administration, Ingestion, Decision Auditing, and Dataset Intelligence")

tab_overview, tab_explorer, tab_lookup, tab_chat = st.tabs([
    "Executive Overview & Ingestion",
    "Records Explorer & Filters",
    "Candidate Lookup & Audit",
    "Talk to Data"
])

# ---------------------------------------------------------
# TAB 1: Executive Overview & Ingestion
# ---------------------------------------------------------
with tab_overview:
    # Ingestion & Dataset Sync
    with st.expander("Dataset Ingestion & Management", expanded=False):
        st.write("Upload a candidate registration Excel workbook (.xlsx) or re-sync the live master dataset.")
        up_col1, up_col2 = st.columns([2, 1])
        with up_col1:
            uploaded_file = st.file_uploader("Upload Excel Dataset (.xlsx)", type=["xlsx"], label_visibility="collapsed")
            if uploaded_file and st.button("Ingest Uploaded File"):
                with st.spinner("Ingesting dataset and evaluating eligibility..."):
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")}
                    resp = request("POST", "/reviewer/upload-workbook", token=token, files=files)
                    if resp.ok:
                        st.success("Workbook ingested and evaluated successfully.")
                        st.rerun()
                    else:
                        st.error(f"Ingestion failed: {resp.text}")
        with up_col2:
            st.write("Re-sync from system master dataset:")
            if st.button("Re-sync Master Dataset", use_container_width=True):
                with st.spinner("Re-syncing dataset..."):
                    resp = request("POST", "/reviewer/upload-workbook", token=token)
                    if resp.ok:
                        st.success("Master dataset re-synced successfully.")
                        st.rerun()
                    else:
                        st.error(f"Re-sync failed: {resp.text}")

    # Fetch live stats
    stats_res = request("GET", "/reviewer/stats", token=token)
    if stats_res.ok:
        stats = stats_res.json()
    else:
        stats = {}
        st.error("Failed to load dashboard statistics.")

    if stats:
        # Live Alert for newly registered portal candidates
        new_ui = stats.get("new_ui_candidates", 0)
        if new_ui > 0:
            st.info(f"Live Update: {new_ui} new candidate(s) registered via the candidate portal are active in the system.")

        # KPI Metrics
        m_col1, m_col2, m_col3, m_col4, m_col5 = st.columns(5)
        m_col1.metric("Total Candidates", stats.get("total_candidates", 0))
        m_col2.metric("Registered", stats.get("total_registered", 0))
        m_col3.metric("Eligible Candidates", stats.get("eligible_count", 0), f"{stats.get('eligibility_rate_pct', 0)}% Rate")
        m_col4.metric("Ineligible Candidates", stats.get("ineligible_count", 0))
        m_col5.metric("Total Revenue", f"${stats.get('total_expected_revenue', 0):,.2f}")

        st.divider()

        # Distribution Breakdowns
        st.subheader("Registration Distribution & Breakdown")
        d_col1, d_col2 = st.columns(2)

        with d_col1:
            st.markdown("#### Fee Tier Distribution")
            tiers = stats.get("fee_tier_counts", {})
            tier_df = pd.DataFrame([
                {"Fee Tier": "Early ($900)", "Candidates": tiers.get("Early", 0)},
                {"Fee Tier": "Standard ($1,200)", "Candidates": tiers.get("Standard", 0)},
                {"Fee Tier": "Late ($1,500)", "Candidates": tiers.get("Late", 0)},
            ])
            st.dataframe(tier_df, hide_index=True, use_container_width=True)

        with d_col2:
            st.markdown("#### Exam Level Distribution")
            lvls = stats.get("level_counts", {})
            lvl_df = pd.DataFrame([
                {"Exam Level": "Level I", "Registrations": lvls.get("Level I", 0)},
                {"Exam Level": "Level II", "Registrations": lvls.get("Level II", 0)},
                {"Exam Level": "Level III", "Registrations": lvls.get("Level III", 0)},
            ])
            st.dataframe(lvl_df, hide_index=True, use_container_width=True)

        st.divider()

        # Country Distribution & Recent Activity
        b_col1, b_col2 = st.columns(2)
        with b_col1:
            st.markdown("#### Top Countries by Candidate Count")
            top_c = stats.get("top_countries", {})
            if top_c:
                c_df = pd.DataFrame([{"Country": k, "Candidates": v} for k, v in top_c.items()])
                st.dataframe(c_df, hide_index=True, use_container_width=True)
        with b_col2:
            st.markdown("#### Recent Candidate Activity")
            recent = stats.get("recent_candidates", [])
            if recent:
                r_df = pd.DataFrame(recent)
                r_df.columns = ["Candidate ID", "Name", "Country", "Status", "Source"]
                st.dataframe(r_df, hide_index=True, use_container_width=True)

# ---------------------------------------------------------
# TAB 2: Records Explorer & Multi-Criteria Filters
# ---------------------------------------------------------
with tab_explorer:
    st.subheader("Candidate & Registration Records Explorer")
    
    rec_res = request("GET", "/reviewer/all-records", token=token)
    if rec_res.ok:
        raw_records = rec_res.json()
    else:
        raw_records = []
        st.error("Failed to load records.")

    if raw_records:
        df = pd.DataFrame(raw_records)

        # Multi-Criteria Filter Controls
        with st.form("records_search_form"):
            f_col1, f_col2, f_col3, f_col4 = st.columns(4)
            with f_col1:
                search_query = st.text_input("Search (ID, Name, Country)", placeholder="e.g. C0353, Noah, India...")
            with f_col2:
                status_filter = st.selectbox("Decision Status", ["All", "Eligible", "Ineligible", "Not Registered"])
            with f_col3:
                level_filter = st.selectbox("Exam Level", ["All", "Level I", "Level II", "Level III"])
            with f_col4:
                tier_filter = st.selectbox("Fee Tier", ["All", "Early", "Standard", "Late", "N/A"])

            f_col5, f_col6, f_col7 = st.columns([1, 1, 1])
            with f_col5:
                waiver_filter = st.selectbox("Waiver Applied", ["All", "With Waiver", "Without Waiver"])
            with f_col6:
                source_filter = st.selectbox("Registration Source", ["All", "Dataset", "Portal UI"])
            with f_col7:
                st.write("") # spacing
                st.write("") # spacing
                search_clicked = st.form_submit_button("Search Records")

        # Apply Filters
        filtered_df = df.copy()
        if search_query:
            q = search_query.strip().lower()
            # If numeric, also search for C-prefixed format (e.g., '353' -> 'c0353')
            numeric_variant = f"c{int(q):04d}" if q.isdigit() else q
            filtered_df = filtered_df[
                filtered_df["candidate_id"].str.lower().str.contains(q) |
                filtered_df["candidate_id"].str.lower().str.contains(numeric_variant) |
                filtered_df["name"].str.lower().str.contains(q) |
                filtered_df["country"].str.lower().str.contains(q)
            ]
        if status_filter != "All":
            if status_filter == "Eligible":
                filtered_df = filtered_df[filtered_df["decision"] == "eligible"]
            elif status_filter == "Ineligible":
                filtered_df = filtered_df[filtered_df["decision"] == "ineligible"]
            elif status_filter == "Not Registered":
                filtered_df = filtered_df[filtered_df["status"] == "Not Registered"]
        if level_filter != "All":
            filtered_df = filtered_df[filtered_df["requested_level"] == level_filter]
        if tier_filter != "All":
            filtered_df = filtered_df[filtered_df["fee_tier"] == tier_filter]
        if waiver_filter != "All":
            if waiver_filter == "With Waiver":
                filtered_df = filtered_df[filtered_df["waiver_code"] != "None"]
            else:
                filtered_df = filtered_df[filtered_df["waiver_code"] == "None"]
        if source_filter != "All":
            src = "dataset" if source_filter == "Dataset" else "ui"
            filtered_df = filtered_df[filtered_df["source"] == src]

        # Display Count & Export
        count_col, exp_col = st.columns([3, 1])
        with count_col:
            st.markdown(f"**Showing {len(filtered_df)} of {len(df)} candidate records**")
        with exp_col:
            st.download_button(
                "Export Filtered CSV",
                filtered_df.to_csv(index=False),
                "cfa_candidate_records.csv",
                "text/csv",
                use_container_width=True
            )

        # Main Table View
        display_columns = [
            "candidate_id", "name", "country", "requested_level", "exam_window",
            "registration_date", "decision", "fee_tier", "final_fee", "waiver_code", "attempt_count", "source"
        ]
        column_renames = {
            "candidate_id": "Candidate ID",
            "name": "Name",
            "country": "Country",
            "requested_level": "Level",
            "exam_window": "Exam Window",
            "registration_date": "Reg Date",
            "decision": "Decision",
            "fee_tier": "Fee Tier",
            "final_fee": "Final Fee ($)",
            "waiver_code": "Waiver",
            "attempt_count": "Attempts",
            "source": "Source"
        }
        st.dataframe(
            filtered_df[display_columns].rename(columns=column_renames),
            hide_index=True,
            use_container_width=True
        )

        st.divider()

        # Candidate Detail Inspector
        st.subheader("Candidate Detail Inspector")
        if not filtered_df.empty:
            cand_options = filtered_df["candidate_id"].tolist()
            selected_cid = st.selectbox("Select Candidate to Inspect", cand_options, format_func=lambda x: f"{x} - {filtered_df[filtered_df['candidate_id']==x]['name'].values[0]}")
            if selected_cid:
                cand_row = filtered_df[filtered_df["candidate_id"] == selected_cid].iloc[0]
                insp_col1, insp_col2, insp_col3, insp_col4 = st.columns(4)
                insp_col1.metric("Candidate ID", cand_row["candidate_id"])
                insp_col2.metric("Name", cand_row["name"])
                insp_col3.metric("Country", cand_row["country"])
                insp_col4.metric("Degree / Experience", cand_row["degree_or_experience"])

                dec_val = cand_row["decision"]
                st.markdown(decision_banner({"decision": dec_val}), unsafe_allow_html=True)
                st.write(f"**Reason Codes:** {cand_row['reason_codes']}")
                
                fee_c1, fee_c2, fee_c3, fee_c4 = st.columns(4)
                fee_c1.metric("Fee Tier", cand_row["fee_tier"])
                fee_c2.metric("Base Fee", f"${float(cand_row['base_fee']):,.2f}")
                fee_c3.metric("Final Fee", f"${float(cand_row['final_fee']):,.2f}")
                fee_c4.metric("Waiver Code", cand_row["waiver_code"])

                st.write(f"**Attempt History Summary:** {cand_row['attempt_summary']}")

# ---------------------------------------------------------
# TAB 3: Candidate Lookup & Audit
# ---------------------------------------------------------
with tab_lookup:
    st.subheader("Individual Candidate Audit")
    candidate_id = st.text_input("Enter Candidate ID", placeholder="e.g. C0001, C0004, or 1")
    if st.button("Audit Candidate") and candidate_id:
        response = request("GET", f"/reviewer/candidates/{candidate_id}", token=token)
        if response.ok:
            data = response.json()
            st.session_state["candidate_focus_id"] = candidate_id
            candidate = data["candidate"]
            registration_request = data.get("registration_request")
            decision = data["decision"]

            st.subheader("Candidate Profile")
            profile_columns = st.columns(4)
            profile_columns[0].metric("Candidate ID", candidate["candidate_id"])
            profile_columns[1].metric("Name", candidate["name"])
            profile_columns[2].metric("Country", candidate["country"])
            profile_columns[3].metric("Degree or Experience", "Yes" if candidate["degree_or_experience"] else "No")

            st.subheader("Eligibility Assessment")
            st.markdown(decision_banner(decision), unsafe_allow_html=True)
            if decision["reason_codes"] == ["ELIGIBLE"]:
                level = registration_request["requested_level"] if registration_request else "the requested level"
                st.success(f"Eligible for {level}. All eligibility rules passed.")
            else:
                st.warning("Review the following rule results:")
                for code in decision["reason_codes"]:
                    st.write(f"- {REASON_LABELS.get(code, code.replace('_', ' ').title())}")

            if registration_request:
                st.subheader("Registration Request Information")
                request_columns = st.columns(4)
                request_columns[0].metric("Requested Level", registration_request.get("requested_level", "N/A"))
                request_columns[1].metric("Exam Window", registration_request.get("exam_window", "November 2026"))
                request_columns[2].metric("Date Registered", str(registration_request.get("registration_timestamp", ""))[:10])
                waiver_txt = registration_request.get("waiver_code") or "None"
                request_columns[3].metric("Waiver Code", waiver_txt)

            fee_columns = st.columns(4)
            fee_columns[0].metric("Fee Tier", str(decision.get("fee_tier", "")).replace("_", " ").title())
            fee_columns[1].metric("Base Fee", f"${float(decision.get('base_fee', 0)):,.2f}")
            fee_columns[2].metric("Discounts", f"${sum(float(item.get('amount', 0)) for item in decision.get('discounts', [])):,.2f}")
            fee_columns[3].metric("Final Fee", f"${float(decision.get('final_fee', 0)):,.2f}")

            st.subheader("Previous Exam Attempt History")
            if data.get("attempt_history"):
                st.dataframe(data["attempt_history"], use_container_width=True, hide_index=True)
            else:
                st.info("No previous exam attempts are recorded.")

            if decision.get("assumptions_applied"):
                with st.expander("Rules and Assumptions Applied"):
                    for assumption in decision["assumptions_applied"]:
                        st.write(f"- {assumption}")
        elif response.status_code == 404:
            st.info("Candidate not found.")
        else:
            st.error(response.text)

# ---------------------------------------------------------
# TAB 4: Talk to Data
# ---------------------------------------------------------
with tab_chat:
    st.subheader("Talk to Data - Dataset Intelligence Assistant")
    st.caption("Ask questions about candidate eligibility, fee tier statistics, expected revenue, rules, or specific candidates.")

    # Suggested Prompts
    st.write("Suggested queries:")
    p_col1, p_col2, p_col3, p_col4 = st.columns(4)
    suggested_q = None
    if p_col1.button("Total Expected Revenue", use_container_width=True):
        suggested_q = "What is the total expected revenue?"
    if p_col2.button("Eligibility Breakdown", use_container_width=True):
        suggested_q = "How many candidates are eligible vs ineligible?"
    if p_col3.button("Fee Tier Breakdown", use_container_width=True):
        suggested_q = "Show fee tier distribution"
    if p_col4.button("Examine C0001", use_container_width=True):
        suggested_q = "Tell me about candidate C0001"

    if "chat_messages" not in st.session_state:
        st.session_state["chat_messages"] = []

    # Display chat history
    for msg in st.session_state["chat_messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Chat Input
    user_query = st.chat_input("Ask a question about the dataset or a candidate...") or suggested_q
    if user_query:
        st.session_state["chat_messages"].append({"role": "user", "content": user_query})
        with st.chat_message("user"):
            st.markdown(user_query)

        with st.spinner("Analyzing dataset..."):
            response = request(
                "POST",
                "/reviewer/talk-to-data",
                token=token,
                json={
                    "question": user_query,
                    "session_id": st.session_state.get("talk_session_id"),
                    "candidate_focus_id": st.session_state.get("candidate_focus_id")
                }
            )
            if response.ok:
                payload = response.json()
                st.session_state["talk_session_id"] = payload["session_id"]
                bot_answer = payload["answer"]
                st.session_state["chat_messages"].append({"role": "assistant", "content": bot_answer})
                with st.chat_message("assistant"):
                    st.markdown(bot_answer)
            else:
                err_msg = "Assistant unavailable. Please verify connection."
                st.session_state["chat_messages"].append({"role": "assistant", "content": err_msg})
                with st.chat_message("assistant"):
                    st.error(err_msg)

    if st.button("Clear Conversation History") and st.session_state.get("talk_session_id"):
        request("POST", "/reviewer/talk-to-data/reset", token=token, json={"session_id": st.session_state["talk_session_id"]})
        st.session_state.pop("talk_session_id", None)
        st.session_state["chat_messages"] = []
        st.rerun()
