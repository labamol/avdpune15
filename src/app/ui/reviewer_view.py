"""Operations reviewer queue view."""

from __future__ import annotations

import streamlit as st

from app.services.review_service import get_manual_review_queue, save_manual_review_decision


def render_reviewer_view() -> None:
    st.subheader("Operations Reviewer")
    queue = get_manual_review_queue()
    if not queue:
        st.info("No manual-review records are currently queued.")
        return

    for item in queue:
        with st.container():
            st.markdown(f"### {item['candidate_name']} ({item['candidate_id']})")
            st.write(f"Application ID: {item['application_id']}")
            st.write(f"Automated outcome: {item['automated_outcome']}")
            st.write(f"Reason: {item['reason']}")
            with st.form(f"review_form_{item['assessment_result_id']}"):
                decision = st.radio("Decision", ["APPROVE", "REJECT"], key=f"decision_{item['assessment_result_id']}")
                reviewer_name = st.text_input("Reviewer name", key=f"reviewer_{item['assessment_result_id']}")
                comment = st.text_area("Comment", key=f"comment_{item['assessment_result_id']}")
                submitted = st.form_submit_button("Save decision")
                if submitted:
                    save_manual_review_decision(
                        assessment_result_id=item["assessment_result_id"],
                        reviewer_name=reviewer_name or "Operations Reviewer",
                        decision=decision,
                        comment=comment,
                    )
                    st.success("Manual review decision saved.")
            st.markdown("---")
