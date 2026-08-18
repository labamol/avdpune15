import sys
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

# Streamlit runs page scripts from ui/pages, so add the repository root for shared imports.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from ui.components.enterprise_theme import apply_enterprise_theme
from ui.http_client import request

apply_enterprise_theme("Batch Evaluation")

if st.session_state.get("role") != "staff" or not st.session_state.get("access_token"):
    st.title("Batch Evaluation & Financial Summary")
    st.caption("Please sign in with reviewer credentials to run batch evaluations and view dataset financials.")
    with st.form("batch_auth_form"):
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

st.title("Batch Decision Processing & Revenue Summary")
st.caption("Execute full-dataset batch evaluations across all registration requests, verify eligibility decisions, analyze visual data distributions, and export audit datasets.")

col_btn, col_info = st.columns([1, 3])
with col_btn:
    run_clicked = st.button("Execute Full Batch Evaluation")

if run_clicked:
    with st.spinner("Processing batch evaluation over all registration records..."):
        response = request("POST", "/batch/run", token=token)
        if response.ok:
            st.session_state["batch"] = response.json()
            st.success("Batch evaluation completed successfully.")
        else:
            st.error(f"Batch evaluation failed: {response.text}")

# If batch has not been run in this session yet, run it automatically to display data
if "batch" not in st.session_state:
    with st.spinner("Loading batch evaluation data..."):
        response = request("POST", "/batch/run", token=token)
        if response.ok:
            st.session_state["batch"] = response.json()

if batch := st.session_state.get("batch"):
    expected_rev = float(batch.get("expected_revenue", 0))
    decisions = batch.get("decision_counts", {})
    fee_tiers = batch.get("fee_tier_counts", {})
    results = batch.get("results", [])

    st.divider()

    # Executive Metrics
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Expected Revenue", f"${expected_rev:,.2f}")
    m2.metric("Eligible Decisions", decisions.get("eligible", 0))
    m3.metric("Ineligible Decisions", decisions.get("ineligible", 0))
    m4.metric("Total Processed Requests", len(results))

    st.divider()

    # Flatten records for analytics & charts
    flat_rows = []
    for r in results:
        reasons = r.get("reason_codes", [])
        if isinstance(reasons, list):
            reasons_str = ", ".join(reasons)
        else:
            reasons_str = str(reasons)

        waiver_val = r.get("waiver_codes", "") or "No Waiver"

        flat_rows.append({
            "Request ID": r.get("request_id", ""),
            "Candidate ID": r.get("candidate_id", ""),
            "Requested Level": r.get("requested_level", ""),
            "Decision": str(r.get("decision", "")).title(),
            "Reason Codes": reasons_str,
            "Fee Tier": str(r.get("fee_tier", "")).title(),
            "Base Fee": float(r.get("base_fee", 0)),
            "Final Fee": float(r.get("final_fee", 0)),
            "Base Fee ($)": f"${float(r.get('base_fee', 0)):,.2f}",
            "Final Fee ($)": f"${float(r.get('final_fee', 0)):,.2f}",
            "Waiver": waiver_val,
        })

    df_results = pd.DataFrame(flat_rows)

    # ---------------------------------------------------------
    # VISUAL DATA CHARTS & ANALYTICS
    # ---------------------------------------------------------
    st.subheader("Visual Analytics & Decision Distribution")

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.markdown("#### Decisions by Exam Level")
        if not df_results.empty:
            level_group = df_results.groupby(["Requested Level", "Decision"]).size().reset_index(name="Count")
            level_chart = alt.Chart(level_group).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
                x=alt.X("Requested Level:N", title="Exam Level", axis=alt.Axis(labelAngle=0)),
                y=alt.Y("Count:Q", title="Number of Candidates"),
                color=alt.Color("Decision:N", scale=alt.Scale(domain=["Eligible", "Ineligible"], range=["#2563EB", "#EF4444"]), legend=alt.Legend(title="Decision")),
                xOffset="Decision:N",
                tooltip=["Requested Level", "Decision", "Count"]
            ).properties(height=260)
            st.altair_chart(level_chart, use_container_width=True)

    with chart_col2:
        st.markdown("#### Expected Revenue by Fee Tier ($)")
        if not df_results.empty:
            tier_rev = df_results[df_results["Decision"] == "Eligible"].groupby("Fee Tier")["Final Fee"].sum().reset_index(name="Revenue")
            # Sort tiers in order Early, Standard, Late
            tier_order = ["Early", "Standard", "Late"]
            tier_rev["Sort"] = tier_rev["Fee Tier"].apply(lambda x: tier_order.index(x) if x in tier_order else 99)
            tier_rev = tier_rev.sort_values("Sort")

            rev_chart = alt.Chart(tier_rev).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, color="#1E3A8A").encode(
                x=alt.X("Fee Tier:N", title="Fee Tier", sort=tier_order, axis=alt.Axis(labelAngle=0)),
                y=alt.Y("Revenue:Q", title="Total Expected Revenue ($)", axis=alt.Axis(format="$,.0f")),
                tooltip=[
                    alt.Tooltip("Fee Tier:N", title="Tier"),
                    alt.Tooltip("Revenue:Q", title="Revenue", format="$,.2f")
                ]
            ).properties(height=260)
            st.altair_chart(rev_chart, use_container_width=True)

    chart_col3, chart_col4 = st.columns(2)

    with chart_col3:
        st.markdown("#### Registration Fee Tier Distribution")
        t_counts = df_results.groupby("Fee Tier").size().reset_index(name="Candidates")
        tier_dist_chart = alt.Chart(t_counts).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, color="#3B82F6").encode(
            x=alt.X("Fee Tier:N", title="Fee Tier", sort=["Early", "Standard", "Late", "N/A"], axis=alt.Axis(labelAngle=0)),
            y=alt.Y("Candidates:Q", title="Number of Candidates"),
            tooltip=["Fee Tier", "Candidates"]
        ).properties(height=240)
        st.altair_chart(tier_dist_chart, use_container_width=True)

    with chart_col4:
        st.markdown("#### Waiver Code Utilization")
        w_counts = df_results.groupby("Waiver").size().reset_index(name="Registrations")
        waiver_chart = alt.Chart(w_counts).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, color="#0284C7").encode(
            x=alt.X("Waiver:N", title="Waiver Applied", axis=alt.Axis(labelAngle=0)),
            y=alt.Y("Registrations:Q", title="Candidates"),
            tooltip=["Waiver", "Registrations"]
        ).properties(height=240)
        st.altair_chart(waiver_chart, use_container_width=True)

    st.divider()

    # Aggregate Tables
    st.subheader("Decision & Fee Tier Breakdown Tables")
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("#### Decisions Distribution Table")
        d_df = pd.DataFrame([
            {"Decision": "Eligible", "Count": decisions.get("eligible", 0)},
            {"Decision": "Ineligible", "Count": decisions.get("ineligible", 0)},
        ])
        st.dataframe(d_df, hide_index=True, use_container_width=True)

    with col_b:
        st.markdown("#### Fee Tier Distribution Table")
        t_df = pd.DataFrame([
            {"Fee Tier": "Early ($900)", "Count": fee_tiers.get("early", fee_tiers.get("Early", 0))},
            {"Fee Tier": "Standard ($1,200)", "Count": fee_tiers.get("standard", fee_tiers.get("Standard", 0))},
            {"Fee Tier": "Late ($1,500)", "Count": fee_tiers.get("late", fee_tiers.get("Late", 0))},
        ])
        st.dataframe(t_df, hide_index=True, use_container_width=True)

    st.divider()

    # Detailed Results Table & CSV Export
    t_head_col, t_exp_col = st.columns([3, 1])
    with t_head_col:
        st.subheader("Comprehensive Batch Audit Results")
        st.caption(f"Showing all {len(results)} evaluated candidate registration requests")

    display_cols = [
        "Request ID", "Candidate ID", "Requested Level", "Decision",
        "Reason Codes", "Fee Tier", "Base Fee ($)", "Final Fee ($)", "Waiver"
    ]

    with t_exp_col:
        st.download_button(
            "Export Batch Results (CSV)",
            df_results[display_cols].to_csv(index=False),
            "cfa_batch_results.csv",
            "text/csv"
        )

    st.dataframe(df_results[display_cols], hide_index=True, use_container_width=True)
