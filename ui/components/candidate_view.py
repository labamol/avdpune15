import streamlit as st
from ui.components.badges import REASON_LABELS, decision_banner, reason_code_badge
from ui.http_client import request


def _safe_float(val, default: float = 0.0) -> float:
    try:
        if val is None:
            return default
        return float(val)
    except (ValueError, TypeError):
        return default


def render_candidate_dashboard(token: str) -> None:
    # Fetch candidate profile and registration status from backend
    info_response = request("GET", "/registrations/candidate-info", token=token)
    if not info_response.ok:
        st.error(f"Failed to fetch candidate details: {info_response.text}")
        if st.button("Sign out"):
            st.session_state.clear()
            st.rerun()
        return

    candidate_info = info_response.json()
    name = candidate_info.get("name", "Candidate")
    cid = candidate_info.get("candidate_id", "")
    country = candidate_info.get("country", "")
    passed = candidate_info.get("passed_levels", [])
    recommended_level = candidate_info.get("recommended_level", "Level I")
    is_registered = candidate_info.get("is_registered", False)
    existing_reg = candidate_info.get("existing_registration")
    attempts = candidate_info.get("attempts", [])

    # Top Header & Logout
    head_col1, head_col2 = st.columns([4, 1])
    with head_col1:
        st.subheader(f"Welcome, {name}")
    with head_col2:
        if st.button("Sign out", key="cand_logout", use_container_width=True):
            st.session_state.clear()
            st.rerun()

    # Candidate Profile Summary
    with st.container():
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Candidate ID", cid)
        col2.metric("Name", name)
        col3.metric("Country", country)
        col4.metric("Passed Levels", ", ".join(passed) if passed else "None")
        st.divider()

    # 1. IF ALREADY REGISTERED: Show prominent Already Registered card & Fees
    if is_registered and existing_reg:
        st.success(f"Already Registered for {existing_reg.get('requested_level', '')} ({existing_reg.get('exam_window', 'November 2026')})")
        
        dec = existing_reg.get("decision", {})
        fee_tier = str(dec.get("fee_tier", "standard")).replace("_", " ").title()
        base_fee = _safe_float(dec.get("base_fee", 0))
        final_fee = _safe_float(dec.get("final_fee", 0))
        discounts = dec.get("discounts", [])
        discount_total = sum(_safe_float(d.get("amount", 0)) for d in discounts)

        st.markdown("#### Registration Information & Fees")
        reg_col1, reg_col2, reg_col3, reg_col4 = st.columns(4)
        reg_col1.metric("Registered Level", existing_reg.get("requested_level", "N/A"))
        reg_col2.metric("Exam Window", existing_reg.get("exam_window", "November 2026"))
        reg_col3.metric("Date Registered", str(existing_reg.get("registration_timestamp", ""))[:10])
        reg_col4.metric("Fee Tier", fee_tier)

        fee_col1, fee_col2, fee_col3 = st.columns(3)
        fee_col1.metric("Base Fee", f"${base_fee:,.2f}")
        fee_col2.metric("Applied Discounts", f"-${discount_total:,.2f}" if discount_total > 0 else "$0.00")
        fee_col3.metric("Final Fee Paid / Payable", f"${final_fee:,.2f}")

        # Decision & Badges
        if dec:
            st.markdown(decision_banner(dec), unsafe_allow_html=True)
            if dec.get("reason_codes"):
                for code in dec.get("reason_codes", []):
                    st.markdown(reason_code_badge(code), unsafe_allow_html=True)

    # 2. IF NOT YET REGISTERED: Show automatic level selection & registration form
    else:
        st.subheader("Exam Registration")
        
        # Fee Tier Schedule
        with st.expander("View CFA Registration Fee Schedule", expanded=False):
            st.markdown("""
            | Fee Tier | Registration Period | Base Fee | Status |
            | :--- | :--- | :--- | :--- |
            | Early | On or before July 15, 2026 | $900.00 | Early Bird Rate |
            | Standard | July 16, 2026 – September 15, 2026 | $1,200.00 | Regular Registration |
            | Late | September 16, 2026 – October 15, 2026 | $1,500.00 | Late Registration |
            | Post-Deadline | After October 15, 2026 | — | Registration Closed |
            """)

        _render_registration_form(token, candidate_info, recommended_level, is_update=False)

    # Attempt History Section
    if attempts:
        st.divider()
        with st.expander("Previous Exam Attempt History", expanded=True):
            st.dataframe(attempts, use_container_width=True, hide_index=True)


def _render_registration_form(token: str, candidate_info: dict, recommended_level: str, is_update: bool = False) -> None:
    levels = ["Level I", "Level II", "Level III"]
    
    if recommended_level in levels:
        default_index = levels.index(recommended_level)
        st.info(f"Eligible Exam Level: Automatically selected {recommended_level} based on your exam history.")
    elif recommended_level == "Completed All Levels":
        st.success("You have already successfully passed all CFA exam levels (Level I, Level II, and Level III).")
        default_index = 2
    else:
        default_index = 0

    # Fee Preview Box
    fee_prev = candidate_info.get("fee_preview", {})
    if fee_prev:
        st.markdown("#### Applicable Fees")
        fee_col1, fee_col2, fee_col3, fee_col4 = st.columns(4)
        fee_col1.metric("Registration Date", str(fee_prev.get("registration_date", ""))[:10])
        fee_col2.metric("Fee Tier", str(fee_prev.get("tier_name", "")))
        base_amt = _safe_float(fee_prev.get('base_fee', 0))
        discount_amt = _safe_float(fee_prev.get('discount_amount', 0))
        final_amt = _safe_float(fee_prev.get('final_payable', 0))
        
        fee_col3.metric("Base Fee", f"${base_amt:,.2f}")
        discount_str = f"-${discount_amt:,.2f}" if discount_amt > 0 else "$0.00"
        fee_col4.metric("Total Payable", f"${final_amt:,.2f}", delta=discount_str if discount_str != "$0.00" else None)
        
        tier_desc = str(fee_prev.get('tier_description', '')).replace('$', '\\$')
        caption_text = f"Applicable fee tier: {fee_prev.get('tier_name')} ({tier_desc})"
        if fee_prev.get("discount_name"):
            disc_name = str(fee_prev.get('discount_name', '')).replace('$', '\\$')
            caption_text += f" - Applied Waiver: {disc_name}"
        st.caption(caption_text)

    form_key = "update_reg_form" if is_update else "new_reg_form"
    with st.form(form_key):
        level = st.selectbox("Exam Level", levels, index=default_index, help="Automatically pre-selected based on candidate eligibility")
        waiver = st.text_input("Waiver Code (Optional)", disabled=candidate_info.get("source") != "dataset", help="Waiver codes apply to eligible candidates.")
        submit_btn = st.form_submit_button("Update Registration" if is_update else "Submit Registration")

    if submit_btn:
        response = request("POST", "/registrations", token=token, json={"requested_level": level, "waiver_code": waiver or None})
        if response.ok:
            result = response.json()
            st.markdown(decision_banner(result), unsafe_allow_html=True)
            for code in result.get("reason_codes", []):
                st.markdown(reason_code_badge(code), unsafe_allow_html=True)
            if result.get("decision") == "eligible":
                st.success("Registration successfully saved.")
                col_a, col_b, col_c = st.columns(3)
                col_a.metric("Fee Tier", str(result.get("fee_tier", "")).replace("_", " ").title())
                col_b.metric("Base Fee", f"${_safe_float(result.get('base_fee', 0)):,.2f}")
                col_c.metric("Final Fee", f"${_safe_float(result.get('final_fee', 0)):,.2f}")
            st.rerun()
        else:
            st.error(response.text)


