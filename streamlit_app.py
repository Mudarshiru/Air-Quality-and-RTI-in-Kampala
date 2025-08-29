"""
Main Streamlit Application - Air Quality Impact Analysis Platform
This is the entry point for the multi-page Streamlit application.
"""

import streamlit as st
import sys
from pathlib import Path

# Add paths
sys.path.append('./src')
sys.path.append('./pages')

# Page configuration
st.set_page_config(
    page_title="Air Quality Impact Analysis",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://github.com/yourrepo/air-quality-analysis',
        'Report a bug': 'https://github.com/yourrepo/issues',
        'About': "# Air Quality Intervention Analysis\nVersion 1.0"
    }
)

# Import custom styling
from utils.styling import apply_custom_css
apply_custom_css()

# Import session state manager
from utils.session_state import initialize_session_state
initialize_session_state()

# Sidebar navigation
st.sidebar.markdown("""
<div style='text-align: center; padding: 20px;'>
    <h1 style='color: white; font-size: 28px; margin-bottom: 0;'>🌍 Air Quality</h1>
    <p style='color: rgba(255,255,255,0.8); font-size: 14px;'>Impact Analysis Platform</p>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("---")

# Navigation menu
page = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Dashboard",
        "📊 Data Explorer",
        "🎯 Intervention Simulator",
        "🗺️ Spatial Analysis",
        "📈 Predictive Modeling",
        "🔬 Sensitivity Analysis",
        "📑 Reports",
        "ℹ️ About"
    ]
)

# Page routing
if page == "🏠 Dashboard":
    from pages.dashboard import render_dashboard
    render_dashboard()
    
elif page == "📊 Data Explorer":
    from pages.data_explorer import render_data_explorer
    render_data_explorer()
    
elif page == "🎯 Intervention Simulator":
    from pages.intervention_simulator import render_intervention_simulator
    render_intervention_simulator()
    
elif page == "🗺️ Spatial Analysis":
    from pages.spatial_analysis import render_spatial_analysis
    render_spatial_analysis()
    
elif page == "📈 Predictive Modeling":
    from pages.predictive_modeling import render_predictive_modeling
    render_predictive_modeling()
    
elif page == "🔬 Sensitivity Analysis":
    from pages.sensitivity_analysis import render_sensitivity_analysis
    render_sensitivity_analysis()
    
elif page == "📑 Reports":
    from pages.reports import render_reports
    render_reports()
    
elif page == "ℹ️ About":
    from pages.about import render_about
    render_about()

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #6b7280; font-size: 12px;'>
    Air Quality Analysis Platform v1.0 | Powered by Advanced Analytics
</div>
""", unsafe_allow_html=True)