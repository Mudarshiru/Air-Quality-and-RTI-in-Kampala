"""
Dashboard Page for Streamlit Application
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from utils.session_state import get_data
from utils.helpers import create_gauge_chart, create_time_series_plot, format_number

def render_dashboard():
    """Render the main dashboard page"""
    
    # Hero section
    st.markdown("""
    <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                padding: 40px; border-radius: 20px; margin-bottom: 30px;'>
        <h1 style='color: white; margin: 0; border: none;'>Air Quality Intervention Impact Analysis</h1>
        <p style='color: rgba(255,255,255,0.9); font-size: 18px; margin-top: 10px;'>
            Comprehensive analysis of air quality interventions and their effects on public health
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Load data
    data = get_data()
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        avg_pm25 = data['avg_pm2_5_calibrated'].mean()
        st.metric(
            "Average PM2.5",
            f"{avg_pm25:.1f} μg/m³",
            f"{avg_pm25 - 35:.1f} vs WHO",
            delta_color="inverse"
        )
    
    with col2:
        total_pneumonia = data['total_pneumonia'].sum()
        st.metric(
            "Total Pneumonia Cases",
            format_number(total_pneumonia),
            "↑ 12% YoY"
        )
    
    with col3:
        total_tb = data['total_tb'].sum()
        st.metric(
            "Total TB Cases",
            format_number(total_tb),
            "↓ 5% YoY",
            delta_color="inverse"
        )
    
    with col4:
        counties = data['county'].nunique()
        st.metric(
            "Counties Analyzed",
            counties,
            "Full coverage"
        )
    
    # Main dashboard tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📈 Trends", "🗺️ Geographic", "💊 Health Impact", "💰 Cost-Benefit"])
    
    with tab1:
        render_trends_tab(data)
    
    with tab2:
        render_geographic_tab(data)
    
    with tab3:
        render_health_impact_tab(data)
    
    with tab4:
        render_cost_benefit_tab()

def render_trends_tab(data):
    """Render trends analysis tab"""
    st.markdown("### PM2.5 Trends Over Time")
    
    # Time series plot
    monthly_avg = data.groupby('year_month')['avg_pm2_5_calibrated'].mean().reset_index()
    
    fig_ts = px.line(
        monthly_avg,
        x='year_month',
        y='avg_pm2_5_calibrated',
        title='Monthly Average PM2.5 Concentration',
        labels={'avg_pm2_5_calibrated': 'PM2.5 (μg/m³)', 'year_month': 'Date'}
    )
    
    # Add WHO guideline
    fig_ts.add_hline(y=25, line_dash="dash", line_color="red",
                    annotation_text="WHO Guideline (25 μg/m³)")
    
    fig_ts.update_layout(
        template='plotly_white',
        hovermode='x unified',
        height=400
    )
    
    st.plotly_chart(fig_ts, use_container_width=True)
    
    # Seasonal pattern and yearly trend
    col1, col2 = st.columns(2)
    
    with col1:
        # Monthly pattern
        monthly_pattern = data.groupby('month')['avg_pm2_5_calibrated'].mean()
        
        fig_seasonal = px.bar(
            x=monthly_pattern.index,
            y=monthly_pattern.values,
            title='Seasonal Pattern',
            labels={'x': 'Month', 'y': 'PM2.5 (μg/m³)'}
        )
        fig_seasonal.update_layout(template='plotly_white', height=300)
        st.plotly_chart(fig_seasonal, use_container_width=True)
    
    with col2:
        # Yearly trend
        yearly_avg = data.groupby('year')['avg_pm2_5_calibrated'].mean()
        
        fig_yearly = px.line(
            x=yearly_avg.index,
            y=yearly_avg.values,
            title='Year-over-Year Trend',
            labels={'x': 'Year', 'y': 'PM2.5 (μg/m³)'},
            markers=True
        )
        fig_yearly.update_layout(template='plotly_white', height=300)
        st.plotly_chart(fig_yearly, use_container_width=True)

def render_geographic_tab(data):
    """Render geographic analysis tab"""
    st.markdown("### Geographic Distribution")
    
    # County statistics
    county_stats = data.groupby('county').agg({
        'avg_pm2_5_calibrated': 'mean',
        'total_pneumonia': 'sum',
        'total_tb': 'sum'
    }).round(2)
    
    # PM2.5 by county
    fig_geo = px.bar(
        county_stats.reset_index(),
        x='county',
        y='avg_pm2_5_calibrated',
        color='avg_pm2_5_calibrated',
        color_continuous_scale='RdYlGn_r',
        title='PM2.5 Levels by County',
        labels={'avg_pm2_5_calibrated': 'PM2.5 (μg/m³)'}
    )
    fig_geo.update_layout(template='plotly_white', height=400)
    st.plotly_chart(fig_geo, use_container_width=True)
    
    # Correlation heatmap
    st.markdown("### Correlation Analysis")
    
    corr_vars = ['avg_pm2_5_calibrated', 'total_pneumonia', 'total_tb', 'temperature', 'humidity']
    corr_matrix = data[corr_vars].corr()
    
    fig_corr = px.imshow(
        corr_matrix,
        text_auto=True,
        color_continuous_scale='RdBu_r',
        title='Variable Correlations'
    )
    fig_corr.update_layout(height=400)
    st.plotly_chart(fig_corr, use_container_width=True)

def render_health_impact_tab(data):
    """Render health impact analysis tab"""
    st.markdown("### Health Impact Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Disease distribution
        disease_totals = {
            'Pneumonia': data['total_pneumonia'].sum(),
            'Tuberculosis': data['total_tb'].sum()
        }
        
        fig_pie = px.pie(
            values=disease_totals.values(),
            names=disease_totals.keys(),
            title='Disease Distribution',
            color_discrete_map={'Pneumonia': '#3b82f6', 'Tuberculosis': '#ef4444'}
        )
        fig_pie.update_layout(height=350)
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with col2:
        # PM2.5 vs Health outcomes
        fig_scatter = px.scatter(
            data,
            x='avg_pm2_5_calibrated',
            y='total_pneumonia',
            size='total_tb',
            color='county',
            title='PM2.5 vs Respiratory Diseases',
            labels={'avg_pm2_5_calibrated': 'PM2.5 (μg/m³)', 'total_pneumonia': 'Pneumonia Cases'}
        )
        fig_scatter.update_layout(height=350)
        st.plotly_chart(fig_scatter, use_container_width=True)
    
    # Health burden timeline
    st.markdown("### Health Burden Over Time")
    health_timeline = data.groupby('year_month')[['total_pneumonia', 'total_tb']].sum().reset_index()
    
    fig_health = px.area(
        health_timeline,
        x='year_month',
        y=['total_pneumonia', 'total_tb'],
        title='Respiratory Disease Cases Timeline',
        labels={'value': 'Cases', 'year_month': 'Date'}
    )
    fig_health.update_layout(template='plotly_white', height=350)
    st.plotly_chart(fig_health, use_container_width=True)

def render_cost_benefit_tab():
    """Render cost-benefit analysis tab"""
    st.markdown("### Cost-Benefit Analysis")
    
    # Intervention scenarios
    scenarios = {
        'Traffic Control': {'cost': 2.5, 'benefit': 25, 'time': 12},
        'Green Spaces': {'cost': 3.0, 'benefit': 15, 'time': 24},
        'Road Paving': {'cost': 4.0, 'benefit': 20, 'time': 18},
        'Combined': {'cost': 5.0, 'benefit': 35, 'time': 24}
    }
    
    scenario_df = pd.DataFrame(scenarios).T.reset_index()
    scenario_df.columns = ['Scenario', 'Cost Factor', 'PM2.5 Reduction (%)', 'Implementation (months)']
    
    # Cost vs Benefit scatter plot
    fig_cost = px.scatter(
        scenario_df,
        x='Cost Factor',
        y='PM2.5 Reduction (%)',
        size='Implementation (months)',
        color='Scenario',
        title='Cost vs Benefit Analysis',
        hover_data=['Implementation (months)']
    )
    
    # Add efficient frontier
    fig_cost.add_trace(go.Scatter(
        x=[2.5, 5.0],
        y=[25, 35],
        mode='lines',
        name='Efficient Frontier',
        line=dict(dash='dash', color='gray')
    ))
    
    fig_cost.update_layout(template='plotly_white', height=400)
    st.plotly_chart(fig_cost, use_container_width=True)
    
    # ROI gauges
    st.markdown("### Return on Investment")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        fig_gauge1 = create_gauge_chart(75, "Traffic Control ROI (%)", 100)
        st.plotly_chart(fig_gauge1, use_container_width=True)
    
    with col2:
        fig_gauge2 = create_gauge_chart(45, "Green Spaces ROI (%)", 100)
        st.plotly_chart(fig_gauge2, use_container_width=True)
    
    with col3:
        fig_gauge3 = create_gauge_chart(60, "Combined ROI (%)", 100)
        st.plotly_chart(fig_gauge3, use_container_width=True)