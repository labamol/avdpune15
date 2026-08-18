import sys
from pathlib import Path

import pandas as pd
import streamlit as st

# Streamlit runs page scripts from ui/pages, so add the repository root for shared imports.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from ui.http_client import request
if st.session_state.get("role") != "staff":
    st.warning("Please sign in as staff.")
    st.stop()
st.title("Batch & Summary")
if st.button("Run Batch"):
    response = request("POST", "/batch/run", token=st.session_state["access_token"])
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
