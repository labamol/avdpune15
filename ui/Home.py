import sys
from pathlib import Path

import streamlit as st

# Streamlit runs page scripts from ui, so add repository root
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ui.components.enterprise_theme import apply_enterprise_theme

apply_enterprise_theme("Home")

# Compact White & Blue Title Banner and Equal Grid Layout
HOME_HTML = """
<div style="background-color: #FFFFFF; border: 1px solid #CBD5E1; border-left: 5px solid #2563EB; padding: 14px 20px; border-radius: 8px; margin-bottom: 20px; box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);">
    <h2 style="color: #1E3A8A !important; margin: 0; font-size: 1.45rem; font-weight: 700; letter-spacing: -0.02em;">
        CFA Exam Registration & Review System
    </h2>
</div>

<style>
.equal-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 20px;
    margin-top: 8px;
}
@media (max-width: 768px) {
    .equal-grid {
        grid-template-columns: 1fr;
    }
}
.equal-card {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    padding: 20px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    min-height: 220px;
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.03);
    transition: all 0.2s ease-in-out;
}
.equal-card:hover {
    border-color: #3B82F6;
    box-shadow: 0 6px 12px -2px rgba(59, 130, 246, 0.08);
    transform: translateY(-2px);
}
.equal-card-header {
    font-size: 1.05rem;
    font-weight: 700;
    color: #1E3A8A;
    margin-bottom: 8px;
    border-bottom: 1px solid #F1F5F9;
    padding-bottom: 6px;
}
.equal-card-body {
    color: #475569;
    font-size: 0.88rem;
    line-height: 1.5;
    margin: 0 0 16px 0;
    flex-grow: 1;
}
.equal-card-btn {
    display: block;
    text-align: center;
    background-color: #2563EB;
    color: #FFFFFF !important;
    font-weight: 600;
    font-size: 0.88rem;
    padding: 9px 16px;
    border-radius: 7px;
    text-decoration: none !important;
    transition: all 0.15s ease-in-out;
    box-shadow: 0 1px 2px rgba(37, 99, 235, 0.2);
}
.equal-card-btn:hover {
    background-color: #1D4ED8;
    color: #FFFFFF !important;
}
.equal-card-btn.alt {
    background-color: #F8FAFC;
    color: #1E3A8A !important;
    border: 1px solid #CBD5E1;
    box-shadow: none;
}
.equal-card-btn.alt:hover {
    background-color: #EFF6FF;
    border-color: #93C5FD;
}
.fee-table {
    font-size: 0.84rem;
    color: #334155;
    margin-bottom: 16px;
    flex-grow: 1;
}
.fee-row {
    display: flex;
    justify-content: space-between;
    padding: 4px 0;
    border-bottom: 1px solid #F8FAFC;
}
</style>

<div class="equal-grid">
    <div class="equal-card">
        <div>
            <div class="equal-card-header">Candidate Portal</div>
            <p class="equal-card-body">Access exam registration profiles, view automated eligibility, examine fee tiers, and manage registrations.</p>
        </div>
        <a href="/Login" target="_self" class="equal-card-btn">Open Candidate Portal</a>
    </div>
    
    <div class="equal-card">
        <div>
            <div class="equal-card-header">Reviewer Portal</div>
            <p class="equal-card-body">Ingest candidate workbooks, monitor executive KPIs, filter candidate records, and query dataset intelligence.</p>
        </div>
        <a href="/Reviewer" target="_self" class="equal-card-btn">Open Reviewer Portal</a>
    </div>

    <div class="equal-card">
        <div>
            <div class="equal-card-header">Batch Decision Processing</div>
            <p class="equal-card-body">Execute full dataset batch evaluations, calculate expected revenue totals, review audit decisions, and export data.</p>
        </div>
        <a href="/Batch_Summary" target="_self" class="equal-card-btn">Open Batch Summary</a>
    </div>

    <div class="equal-card">
        <div>
            <div class="equal-card-header">Fee Schedule & Deadlines</div>
            <div class="fee-table">
                <div class="fee-row"><span style="font-weight: 600; color: #1E3A8A;">Early Bird ($900):</span><span>By July 15, 2026</span></div>
                <div class="fee-row"><span style="font-weight: 600; color: #1E3A8A;">Standard Rate ($1,200):</span><span>July 16 – Sep 15, 2026</span></div>
                <div class="fee-row"><span style="font-weight: 600; color: #1E3A8A;">Late Rate ($1,500):</span><span>Sep 16 – Oct 15, 2026</span></div>
            </div>
        </div>
        <a href="/Register" target="_self" class="equal-card-btn">Register for Exam</a>
    </div>
</div>
"""

st.html(HOME_HTML)
