import streamlit as st
import queries as q
import charts as c

st.set_page_config(
    page_title="HealthTrack BI",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
        background-color: #0F172A;
        color: #CBD5E1;
    }
    
    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #0D2B2B;
        border-right: 1px solid #134E4A;
    }
    
    /* KPI Cards */
    .kpi-card {
        background: linear-gradient(135deg, #1E293B, #0F172A);
        border: 1px solid #0F766E;
        border-radius: 14px;
        padding: 20px 24px;
        text-align: center;
        transition: transform 0.2s ease;
        min-height: 140px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
    }
    .kpi-card:hover { transform: translateY(-3px); }
    .kpi-label { font-size: 0.78rem; color: #64748B; letter-spacing: 0.08em; text-transform: uppercase; margin-bottom: 6px; }
    .kpi-value { font-size: 2rem; font-weight: 700; color: #F8FAFC; }
    .kpi-delta { font-size: 0.70rem; color: #2DD4BF; margin-top: 4px; text-align: center; width: 100%; }
    
    /* Section headers */
    .section-header {
        font-size: 1rem;
        font-weight: 600;
        color: #94A3B8;
        letter-spacing: 0.6em;
        text-transform: uppercase;
        margin: 28px 0 12px 0;
        border-bottom: 1px solid #134E4A;
        padding-bottom: 6px;
    }
    
    /* Dataframe */
    .stDataframe { border-radius: 10px; }
    .stTabs [data-baseweb="tab-panel"] {
        padding-top: 20px;
    }
    .element-container {
        margin-bottom: 16px;
    }
    [data-testid="column"] {
        padding: 0 12px;
    }
    
    .block-container {
        padding: 2rem 3rem !important;
    }
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] { background-color: #1E293B; border-radius: 10px; }
    .stTabs [data-baseweb="tab"]      { color: #94A3B8; }
    .stTabs [aria-selected="true"]    { color: #2DD4BF !important; border-bottom: 2px solid #2DD4BF; }
    
    .stTabs [data-baseweb="tab"] {
        padding: 15px 30px !important;
        margin-right: 14px !important;
    }
    
    /* Hide Streamlit watermark */
    #MainMenu, footer { visibility: hidden; }  
    
    /* Download buttons */
    .stDownloadButton > button {
        background-color: #0F766E;
        color: white;
        border-radius: 8px;
        border: none;
        padding: 8px 20px;
        font-weight: 600;
    }
    .stDownloadButton > button:hover { background-color: #0D9488; }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 🏥 HealthTrack BI")
    st.markdown("---")

    years = q.get_distinct_years()
    departments = q.get_distinct_departments()
    statuses = ["All", "Discharged", "Admitted", "Under Observation", "Referred"]
    genders = ["All", "Male", "Female"]

    selected_year = st.selectbox("📆 Year", years)
    selected_dept = st.selectbox("🏨 Department", departments)
    selected_status = st.selectbox("📋 Status", statuses)
    selected_gender = st.selectbox("👤 Gender", genders)

    st.markdown("---")
    st.markdown(
        "<small style='color:#475569;'>Built with Python • Streamlit • SQLite • Plotly</small>",
        unsafe_allow_html=True,
    )
filters = {
    "year":        selected_year,
    "department":  selected_dept,
    "status":      selected_status,
    "gender":      selected_gender,
}

st.markdown("# 🏥 HealthTrack BI Dashboard")
st.markdown(
    f"Showing data for: **{selected_year}** • **{selected_dept}** • "
    f"Status: **{selected_status}** • Gender: **{selected_gender}**"
)
st.markdown("---")


total_visits = q.get_total_visits(filters)
total_revenue = q.get_total_revenue(filters)
avg_wait = q.get_avg_wait_time(filters)
avg_stay = q.get_avg_stay_days(filters)


k1, k2, k3, k4 = st.columns(4)

with k1:
    st.markdown(f"""
    <div class="kpi-card">
       <div class="kpi-label">Total Visits:</div>
       <div class="kpi-value">{total_visits}</div>
       <div class="kpi-delta">📈 Patients encounters</div>
      
    </div>""", unsafe_allow_html=True)

with k2:
    revenue_display = f"{total_revenue/1_000_000_000:.2f}B"
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Total Revenue (₦):</div>
        <div class="kpi-value">{revenue_display}</div>
        <div class="kpi-delta">💳 Billed</div>
    </div>""",unsafe_allow_html=True)

with k3:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Avg. Wait Time:</div>
        <div class="kpi-value">{avg_wait} min</div>
        <div class="kpi-delta">⏰ Per Visit</div>
    </div>""",unsafe_allow_html=True)

with k4:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Avg. Stay (Days)</div>
        <div class="kpi-value">{avg_stay}</div>
        <div class="kpi-delta">🛏️ Inpatient average</div>  
    </div>""", unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Overview", "🏥 Departments & Doctors",
    "👤 Patient Demographics", "📋 Data Explorer"
])

with tab1:
    st.markdown('<div class="section-header">Visit & Revenue Trends</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        monthly_df = q.get_monthly_visits_trend(filters)
        st.plotly_chart(c.line_monthly_visits(monthly_df), use_container_width=True)
    with col2:
        st.plotly_chart(c.line_monthly_wait(monthly_df), use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        status_df = q.get_status_distribution(filters)
        st.plotly_chart(c.pie_status_distribution(status_df), use_container_width=True)
    with col4:
        city_df = q.get_city_visits(filters)
        st.plotly_chart(c.bar_city_visits(city_df), use_container_width=True)


with tab2:
    st.markdown('<div class="section-header">Departments Performance</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        dept_visits_df = q.get_visits_by_department(filters)
        st.plotly_chart(c.bar_visits_by_department(dept_visits_df), use_container_width=True)
    with col2:
        dept_rev_df = q.get_revenue_by_department(filters)
        st.plotly_chart(c.bar_revenue_by_department(dept_rev_df), use_container_width=True)

    st.markdown('<div class="section-header">Wait Time Heatmap</div>', unsafe_allow_html=True)
    heatmap_df = q.get_wait_time_heatmap(filters)
    st.plotly_chart(c.heatmap_wait_time(heatmap_df), use_container_width=True)

    st.markdown('<div class="section-header">Top Doctors & Diagnoses</div>', unsafe_allow_html=True)

    col3, col4 = st.columns(2)
    with col3:
        doctors_df = q.get_top_doctors_by_visit(filters)
        st.plotly_chart(c.bar_top_doctors(doctors_df), use_container_width=True)
    with col4:
        diag_df = q.get_top_diagnoses(filters)
        st.plotly_chart(c.bar_top_diagnosis(diag_df), use_container_width=True)

with tab3:
    st.markdown('<div class="section-header">Raw Visit Records</div>', unsafe_allow_html=True)

    raw_df = q.get_raw_visits_table(filters, limit=200)

    search = st.text_input("🔍 Search patient name or diagnosis", "")
    if search:
        mask = (
            raw_df["patient"].str.contains(search, case=False, na=False) |
            raw_df["diagnosis"].str.contains(search, case=False, na=False)
        )
        raw_df = raw_df[mask]

    st.dataframe(
        raw_df.style.format({"bill_amount": "₦{:,.2f}"}),
        use_container_width=True,
        height=430,
    )
    csv_data = raw_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download as CSV",
        data=csv_data,
        file_name="healthtrack_visits.csv",
        mime="text/csv",
    )