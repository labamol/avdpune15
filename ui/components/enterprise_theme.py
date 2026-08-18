import streamlit as st

ENTERPRISE_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    color: #1E293B;
}

/* Completely remove default Streamlit header overlay and sidebar controls */
header[data-testid="stHeader"] {
    display: none !important;
}

section[data-testid="stSidebar"],
div[data-testid="collapsedControl"],
button[data-testid="stSidebarCollapseButton"] {
    display: none !important;
}

/* Background & layout */
.stApp {
    background-color: #F8FAFC;
}

.block-container {
    padding-top: 2rem !important;
    padding-bottom: 3rem !important;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
    max-width: 1280px !important;
}

/* Cohesive Flexbox Navigation Bar */
.cfa-nav-container {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 12px 24px;
    margin-bottom: 24px;
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.04);
}

.cfa-nav-brand {
    display: flex;
    align-items: center;
    gap: 8px;
}

.cfa-badge {
    background-color: #1E3A8A;
    color: #FFFFFF;
    font-size: 0.8rem;
    font-weight: 700;
    padding: 4px 8px;
    border-radius: 4px;
    letter-spacing: 0.05em;
}

.cfa-title {
    font-size: 1.1rem;
    font-weight: 700;
    color: #1E3A8A;
    letter-spacing: -0.01em;
}

.cfa-nav-links {
    display: flex;
    align-items: center;
    gap: 12px;
}

.cfa-nav-tab {
    display: inline-block;
    background-color: #F8FAFC;
    color: #334155 !important;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 8px 18px;
    font-size: 0.9rem;
    font-weight: 600;
    text-decoration: none !important;
    transition: all 0.2s ease-in-out;
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.02);
}

.cfa-nav-tab:hover {
    background-color: #2563EB;
    color: #FFFFFF !important;
    border-color: #1D4ED8;
    box-shadow: 0 4px 6px -1px rgba(37, 99, 235, 0.2);
    transform: translateY(-1px);
}

.cfa-nav-tab.active {
    background-color: #1E3A8A;
    color: #FFFFFF !important;
    border-color: #1E3A8A;
}

.cfa-user-status {
    background-color: #F1F5F9;
    color: #475569;
    border: 1px solid #E2E8F0;
    font-weight: 600;
    font-size: 0.82rem;
    padding: 6px 14px;
    border-radius: 9999px;
    white-space: nowrap;
}

/* Header styles */
h1 {
    color: #1E3A8A !important;
    font-weight: 700 !important;
    letter-spacing: -0.02em;
}

h2, h3, h4, h5, h6 {
    color: #0F172A !important;
    font-weight: 600 !important;
    letter-spacing: -0.01em;
}

/* Metric cards */
div[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 14px 18px;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
    transition: all 0.2s ease-in-out;
}

div[data-testid="stMetric"]:hover {
    border-color: #3B82F6;
    box-shadow: 0 4px 6px -1px rgba(59, 130, 246, 0.1);
}

div[data-testid="stMetricLabel"] {
    color: #64748B !important;
    font-size: 0.82rem !important;
    font-weight: 600 !important;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

div[data-testid="stMetricValue"] {
    color: #1E3A8A !important;
    font-weight: 700 !important;
    font-size: 1.6rem !important;
}

/* Custom Enterprise Cards */
.enterprise-card {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 20px;
    margin-bottom: 16px;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
}

.enterprise-card-header {
    font-size: 1.1rem;
    font-weight: 600;
    color: #1E3A8A;
    margin-bottom: 12px;
    border-bottom: 1px solid #F1F5F9;
    padding-bottom: 8px;
}

/* Status Badges */
.badge-eligible {
    display: inline-block;
    background-color: #DCFCE7;
    color: #166534;
    font-weight: 600;
    font-size: 0.78rem;
    padding: 4px 10px;
    border-radius: 9999px;
    border: 1px solid #BBF7D0;
}

.badge-ineligible {
    display: inline-block;
    background-color: #FEE2E2;
    color: #991B1B;
    font-weight: 600;
    font-size: 0.78rem;
    padding: 4px 10px;
    border-radius: 9999px;
    border: 1px solid #FECACA;
}

/* Decision Banners */
.decision-banner {
    padding: 12px 18px;
    border-radius: 8px;
    font-weight: 600;
    font-size: 0.95rem;
    margin: 12px 0;
}

.decision-banner--eligible {
    background-color: #F0FDF4;
    color: #15803D;
    border: 1px solid #BBF7D0;
}

.decision-banner--ineligible {
    background-color: #FEF2F2;
    color: #B91C1C;
    border: 1px solid #FECACA;
}

/* Reason Badges */
.reason-badge {
    display: inline-block;
    background-color: #F1F5F9;
    color: #334155;
    font-size: 0.82rem;
    font-weight: 500;
    padding: 4px 10px;
    border-radius: 6px;
    margin: 4px 4px 4px 0;
    border: 1px solid #E2E8F0;
}

/* Buttons */
.stButton > button,
.stButton > button:hover,
.stButton > button:focus,
.stButton > button:active,
.stDownloadButton > button,
.stDownloadButton > button:hover,
.stDownloadButton > button:focus,
.stDownloadButton > button:active,
div[data-testid="stFormSubmitButton"] > button,
div[data-testid="stFormSubmitButton"] > button:hover,
div[data-testid="stFormSubmitButton"] > button:focus,
div[data-testid="stFormSubmitButton"] > button:active {
    background-color: #2563EB !important;
    color: #FFFFFF !important;
    font-weight: 600 !important;
    border-radius: 6px !important;
    border: none !important;
    padding: 8px 18px !important;
    box-shadow: 0 1px 3px rgba(37, 99, 235, 0.2) !important;
}

.stButton > button *,
.stDownloadButton > button *,
div[data-testid="stFormSubmitButton"] > button *,
.stButton > button p,
.stDownloadButton > button p,
div[data-testid="stFormSubmitButton"] > button p,
.stButton > button span,
.stDownloadButton > button span,
div[data-testid="stFormSubmitButton"] > button span,
.stButton > button div,
.stDownloadButton > button div,
div[data-testid="stFormSubmitButton"] > button div {
    color: #FFFFFF !important;
    font-weight: 600 !important;
}

.stButton > button:hover,
.stDownloadButton > button:hover,
div[data-testid="stFormSubmitButton"] > button:hover {
    background-color: #1D4ED8 !important;
    color: #FFFFFF !important;
}

.stButton > button:hover *,
.stDownloadButton > button:hover *,
div[data-testid="stFormSubmitButton"] > button:hover * {
    color: #FFFFFF !important;
}

.stButton > button:active,
.stDownloadButton > button:active,
div[data-testid="stFormSubmitButton"] > button:active {
    background-color: #1E40AF !important;
    color: #FFFFFF !important;
}

.stButton > button:active *,
.stDownloadButton > button:active *,
div[data-testid="stFormSubmitButton"] > button:active * {
    color: #FFFFFF !important;
}

/* Tabs */
div[data-testid="stTabs"] button {
    font-weight: 600;
    color: #64748B;
    padding: 10px 16px;
}

div[data-testid="stTabs"] button[aria-selected="true"] {
    color: #2563EB;
    border-bottom: 2px solid #2563EB;
}

/* Tables */
div[data-testid="stDataFrame"] {
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    overflow: hidden;
    background-color: #FFFFFF;
}

/* Dividers */
hr {
    border-color: #E2E8F0 !important;
    margin: 18px 0 !important;
}
</style>
"""


def apply_enterprise_theme(page_title: str | None = None) -> None:
    if page_title:
        st.set_page_config(
            page_title=f"{page_title} - CFA Registration Portal",
            layout="wide",
            initial_sidebar_state="collapsed"
        )
    st.html(ENTERPRISE_CSS)
    render_navbar(page_title or "Home")


def render_navbar(active_page: str = "Home") -> None:
    role = st.session_state.get("role")
    if role == "candidate":
        cid = st.session_state.get("candidate_id", "Candidate")
        user_status = f"Candidate: {cid}"
    elif role == "staff":
        user_status = "Staff: Reviewer"
    else:
        user_status = "Not signed in"

    home_active = "active" if active_page == "Home" else ""
    login_active = "active" if "Login" in active_page or "Candidate Portal" in active_page else ""
    reg_active = "active" if "Registration" in active_page else ""
    rev_active = "active" if "Reviewer" in active_page else ""
    batch_active = "active" if "Batch" in active_page else ""

    navbar_html = f"""
    <div class="cfa-nav-container">
        <div class="cfa-nav-brand">
            <span class="cfa-badge">CFA</span>
            <span class="cfa-title">Portal</span>
        </div>
        <div class="cfa-nav-links">
            <a href="/" target="_self" class="cfa-nav-tab {home_active}">Home</a>
            <a href="/Login" target="_self" class="cfa-nav-tab {login_active}">Login</a>
            <a href="/Register" target="_self" class="cfa-nav-tab {reg_active}">Register</a>
            <a href="/Reviewer" target="_self" class="cfa-nav-tab {rev_active}">Reviewer</a>
            <a href="/Batch_Summary" target="_self" class="cfa-nav-tab {batch_active}">Batch Summary</a>
        </div>
        <div class="cfa-nav-user">
            <span class="cfa-user-status">{user_status}</span>
        </div>
    </div>
    """
    st.html(navbar_html)

