import os
import pandas as pd
import requests
import streamlit as st

api = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
if st.session_state.get("role") != "staff":
    st.warning("Please sign in as staff.")
    st.stop()
headers = {"Authorization": f"Bearer {st.session_state['access_token']}"}
st.title("Batch & Summary")
if st.button("Run Batch"):
    response = requests.post(f"{api}/batch/run", headers=headers)
    if response.ok:
        st.session_state["batch"] = response.json()
    else:
        st.error(response.text)
if batch := st.session_state.get("batch"):
    st.metric("Expected revenue", f"${batch['expected_revenue']:.2f}")
    st.json({"decisions": batch["decision_counts"], "fee_tiers": batch["fee_tier_counts"]})
    table = pd.DataFrame(batch["results"])
    st.dataframe(table)
    st.download_button("Download CSV", table.to_csv(index=False), "batch-results.csv", "text/csv")
