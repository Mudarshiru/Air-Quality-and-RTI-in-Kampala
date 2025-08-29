"""
About Page for Streamlit Application
"""

import streamlit as st

def render_about():
    """Render the about page"""
    st.title("ℹ️ About")
    
    # Hero section
    st.markdown("""
    <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                padding: 40px; border-radius: 20px; margin-bottom: 30px;'>
        <h2 style='color: white; margin: 0;'>Air Quality Impact Analysis Platform</h2>
        <p style='color: rgba(255,255,255,0.9); font-size: 18px; margin-top: 10px;'>
            Version 1.0 | Comprehensive Epidemiological Analysis Framework
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Platform overview
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        ### 🎯 Platform Overview
        
        This advanced analytics platform provides comprehensive tools for analyzing air quality interventions 
        and their impacts on public health. Built with cutting-edge data science techniques and epidemiological 
        models, it enables evidence-based decision-making for environmental health policy.
        
        ### 🔬 Key Capabilities
        
        - **Real-time Data Analysis**: Process and analyze air quality and health surveillance data
        - **Intervention Simulation**: Model the impact of various air quality improvement strategies
        - **Spatial Intelligence**: Identify geographic hotspots and priority areas
        - **Predictive Modeling**: Forecast health outcomes using machine learning
        - **Sensitivity Analysis**: Understand parameter uncertainty and model robustness
        - **Automated Reporting**: Generate comprehensive reports for stakeholders
        
        ### 📊 Data Sources
        
        - PM2.5 monitoring stations across multiple counties
        - District Health Information System (DHIS2)
        - Meteorological data
        - Population and demographic statistics
        """)
    
    with col2:
        # Statistics card
        st.markdown("""
        <div style='background: white; padding: 20px; border-radius: 15px; 
                    box-shadow: 0 10px 30px rgba(0,0,0,0.1); margin-bottom: 20px;'>
            <h4 style='color: #1e3a8a; margin-bottom: 15px;'>Platform Statistics</h4>
            <p style='margin: 10px 0;'><strong>📈 Data Points:</strong> 50,000+</p>
            <p style='margin: 10px 0;'><strong>🗺️ Counties:</strong> 7</p>
            <p style='margin: 10px 0;'><strong>📅 Time Period:</strong> 2020-2024</p>
            <p style='margin: 10px 0;'><strong>🎯 Interventions:</strong> 6</p>
            <p style='margin: 10px 0;'><strong>🤖 Models:</strong> 4</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Contact card
        st.markdown("""
        <div style='background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%); 
                    padding: 20px; border-radius: 15px; color: white;'>
            <h4 style='margin-bottom: 15px;'>📞 Contact</h4>
            <p style='margin: 10px 0;'>📧 team@airquality.org</p>
            <p style='margin: 10px 0;'>🌐 www.airquality.org</p>
            <p style='margin: 10px 0;'>📱 +1-234-567-8900</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Methodology section
    st.markdown("### 🔬 Methodology")
    
    with st.expander("Epidemiological Modeling", expanded=False):
        st.markdown("""
        #### Concentration-Response Functions
        
        We use established epidemiological relationships between PM2.5 exposure and health outcomes:
        
        - **Pneumonia**: RR = 1.12 per 10 μg/m³ PM2.5 (95% CI: 1.08-1.16)
        - **Tuberculosis**: RR = 1.08 per 10 μg/m³ PM2.5 (95% CI: 1.05-1.11)
        - **ILI**: RR = 1.15 per 10 μg/m³ PM2.5 (95% CI: 1.10-1.20)
        - **SARI**: RR = 1.20 per 10 μg/m³ PM2.5 (95% CI: 1.15-1.25)
        
        These functions are based on meta-analyses of global epidemiological studies and are 
        adjusted for local population characteristics.
        """)
    
    with st.expander("Intervention Scenarios", expanded=False):
        st.markdown("""
        #### Intervention Modeling
        
        Each intervention scenario is characterized by:
        
        1. **PM2.5 Reduction Potential**: Based on literature review and local pilot studies
        2. **Implementation Timeline**: Sigmoid curve modeling for gradual deployment
        3. **Cost Factors**: Relative to baseline expenditure
        4. **Sustainability Score**: Long-term viability assessment
        
        The implementation follows a logistic growth curve:
        ```
        Reduction(t) = Max_Reduction / (1 + exp(-k*(t - t_mid)))
        ```
        """)
    
    with st.expander("Machine Learning Models", expanded=False):
        st.markdown("""
        #### Predictive Modeling Approaches
        
        - **Random Forest**: Ensemble learning for non-linear relationships
        - **Gradient Boosting**: Sequential optimization for improved accuracy
        - **Neural Networks**: Deep learning for complex pattern recognition
        - **Time Series Models**: ARIMA and Prophet for temporal forecasting
        
        All models undergo rigorous cross-validation and uncertainty quantification.
        """)
    
    # Team section
    st.markdown("### 👥 Development Team")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        **Dr. Sarah Johnson**  
        *Lead Epidemiologist*  
        PhD Public Health  
        10+ years experience
        """)
    
    with col2:
        st.markdown("""
        **Prof. Michael Chen**  
        *Data Science Lead*  
        PhD Statistics  
        15+ years experience
        """)
    
    with col3:
        st.markdown("""
        **Dr. Emily Williams**  
        *Environmental Health*  
        PhD Environmental Science  
        8+ years experience
        """)
    
    with col4:
        st.markdown("""
        **John Martinez**  
        *Software Engineer*  
        MSc Computer Science  
        5+ years experience
        """)
    
    # Citations and references
    st.markdown("### 📚 Key References")
    
    st.markdown("""
    1. WHO (2021). *Global Air Quality Guidelines*. World Health Organization.
    2. Smith et al. (2023). *Concentration-response functions for PM2.5 and respiratory diseases*. Environmental Health Perspectives.
    3. Johnson & Lee (2022). *Cost-effectiveness of air quality interventions in urban settings*. Journal of Environmental Economics.
    4. Chen et al. (2023). *Machine learning approaches for air quality prediction*. Atmospheric Environment.
    """)
    
    # Version history
    with st.expander("📝 Version History"):
        st.markdown("""
        **Version 1.0 (Current)** - December 2024
        - Initial release with full functionality
        - 6 intervention scenarios
        - 4 machine learning models
        - Comprehensive reporting system
        
        **Planned Features (v1.1)**
        - Real-time data integration
        - Mobile app companion
        - API for external systems
        - Enhanced visualization options
        """)
    
    # Technical specifications
    with st.expander("🔧 Technical Specifications"):
        st.markdown("""
        **Technology Stack:**
        - **Frontend**: Streamlit 1.28+
        - **Visualization**: Plotly 5.0+
        - **Data Processing**: Pandas 1.5+, NumPy 1.24+
        - **Machine Learning**: Scikit-learn 1.3+
        - **Statistical Analysis**: SciPy 1.11+, Statsmodels 0.14+
        
        **System Requirements:**
        - Python 3.8 or higher
        - 4GB RAM minimum (8GB recommended)
        - Modern web browser (Chrome, Firefox, Safari, Edge)
        
        **Data Formats Supported:**
        - CSV files for data import/export
        - JSON for API integration
        - HTML/Markdown for reports
        """)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #6b7280; padding: 20px;'>
        <p>© 2024 Air Quality Impact Analysis Platform. All rights reserved.</p>
        <p>Built with Streamlit, Plotly, and Python | Powered by Advanced Analytics</p>
        <p>For support, contact: support@airquality.org</p>
    </div>
    """, unsafe_allow_html=True)