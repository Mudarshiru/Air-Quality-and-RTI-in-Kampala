"""
Spatial Analysis Page for Streamlit Application
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from utils.session_state import get_data, save_to_session
from utils.helpers import format_number

def render_spatial_analysis():
    """Render the spatial analysis page"""
    st.title("🗺️ Spatial Analysis")
    st.markdown("Analyze geographic patterns and identify high-priority areas for intervention")
    
    # Load data
    data = get_data()
    
    # Calculate county statistics
    county_stats = calculate_county_statistics(data)
    save_to_session('county_stats', county_stats)
    
    # Main tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "🗺️ County Overview", 
        "🔥 Hotspot Analysis", 
        "📊 Vulnerability Assessment", 
        "🎯 Priority Areas"
    ])
    
    with tab1:
        render_county_overview(data, county_stats)
    
    with tab2:
        render_hotspot_analysis(data)
    
    with tab3:
        render_vulnerability_assessment(county_stats)
    
    with tab4:
        render_priority_areas(county_stats)

def calculate_county_statistics(data):
    """Calculate comprehensive county-level statistics"""
    county_stats = data.groupby('county').agg({
        'avg_pm2_5_calibrated': ['mean', 'std', 'min', 'max'],
        'total_pneumonia': ['sum', 'mean'],
        'total_tb': ['sum', 'mean'],
        'population_density': 'mean'
    }).round(2)
    
    # Flatten column names
    county_stats.columns = ['_'.join(col).strip() for col in county_stats.columns.values]
    
    # Calculate vulnerability index
    county_stats['vulnerability_index'] = (
        county_stats['health_burden'] = county_stats['total_pneumonia_sum'] + county_stats['total_tb_sum']
        priority_col = 'health_burden'
    else:
        priority_col = 'population_density_mean'
    
    priority_areas = county_stats.nlargest(n_priority, priority_col)
    
    # Display priority areas
    st.markdown(f"#### Top {n_priority} Priority Areas")
    
    for i, (county, data) in enumerate(priority_areas.iterrows(), 1):
        with st.expander(f"Priority #{i}: {county}", expanded=(i==1)):
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("PM2.5", f"{data['avg_pm2_5_calibrated_mean']:.1f} μg/m³")
            
            with col2:
                st.metric("Pneumonia Cases", format_number(data['total_pneumonia_sum']))
            
            with col3:
                st.metric("TB Cases", format_number(data['total_tb_sum']))
            
            with col4:
                st.metric("Vulnerability", f"{data['vulnerability_index']:.2f}")
            
            # Recommended interventions
            st.markdown("**Recommended Interventions:**")
            
            if data['avg_pm2_5_calibrated_mean'] > 40:
                st.write("• 🚗 Traffic emission controls (High PM2.5)")
            if data['population_density_mean'] > county_stats['population_density_mean'].median():
                st.write("• 🌳 Urban green space expansion (High density)")
            if data['total_pneumonia_sum'] > county_stats['total_pneumonia_sum'].median():
                st.write("• 🏥 Enhanced health services (High disease burden)")
            
            # Investment priority
            investment = 1000000 * data['vulnerability_index'] * 2  # Simplified calculation
            st.info(f"💰 Recommended Investment: ${investment:,.0f}")['avg_pm2_5_calibrated_mean'] / county_stats['avg_pm2_5_calibrated_mean'].max() * 0.4 +
        county_stats['total_pneumonia_sum'] / county_stats['total_pneumonia_sum'].max() * 0.3 +
        county_stats['total_tb_sum'] / county_stats['total_tb_sum'].max() * 0.2 +
        county_stats['population_density_mean'] / county_stats['population_density_mean'].max() * 0.1
    )
    
    return county_stats

def render_county_overview(data, county_stats):
    """Render county overview tab"""
    st.markdown("### County-Level Statistics")
    
    # County selector
    selected_county = st.selectbox(
        "Select County for Detailed View",
        options=county_stats.index.tolist(),
        index=0
    )
    
    # Display county metrics
    county_data = county_stats.loc[selected_county]
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Avg PM2.5",
            f"{county_data['avg_pm2_5_calibrated_mean']:.1f} μg/m³",
            f"σ = {county_data['avg_pm2_5_calibrated_std']:.1f}"
        )
    
    with col2:
        st.metric(
            "Total Pneumonia",
            format_number(county_data['total_pneumonia_sum']),
            f"Avg: {county_data['total_pneumonia_mean']:.1f}"
        )
    
    with col3:
        st.metric(
            "Total TB",
            format_number(county_data['total_tb_sum']),
            f"Avg: {county_data['total_tb_mean']:.1f}"
        )
    
    with col4:
        vuln_score = county_data['vulnerability_index']
        vuln_level = "High" if vuln_score > 0.7 else "Medium" if vuln_score > 0.4 else "Low"
        st.metric(
            "Vulnerability",
            f"{vuln_score:.2f}",
            vuln_level
        )
    
    # County comparison chart
    st.markdown("### County Comparison")
    
    metric_to_plot = st.selectbox(
        "Select Metric to Compare",
        options=[
            'avg_pm2_5_calibrated_mean', 
            'total_pneumonia_sum', 
            'total_tb_sum', 
            'vulnerability_index'
        ],
        format_func=lambda x: x.replace('_', ' ').title()
    )
    
    fig_county = px.bar(
        county_stats.reset_index(),
        x='county',
        y=metric_to_plot,
        color=metric_to_plot,
        color_continuous_scale='RdYlGn_r',
        title=f'{metric_to_plot.replace("_", " ").title()} by County'
    )
    
    fig_county.update_layout(
        template='plotly_white',
        height=400
    )
    
    st.plotly_chart(fig_county, use_container_width=True)
    
    # Time series for selected county
    st.markdown(f"### Trends for {selected_county}")
    
    county_timeseries = data[data['county'] == selected_county].copy()
    
    fig_ts = make_subplots(
        rows=2,
        cols=1,
        subplot_titles=['PM2.5 Levels', 'Health Outcomes'],
        shared_xaxes=True
    )
    
    fig_ts.add_trace(
        go.Scatter(
            x=county_timeseries['year_month'],
            y=county_timeseries['avg_pm2_5_calibrated'],
            mode='lines+markers',
            name='PM2.5',
            line=dict(color='#3b82f6', width=2)
        ),
        row=1, col=1
    )
    
    fig_ts.add_trace(
        go.Scatter(
            x=county_timeseries['year_month'],
            y=county_timeseries['total_pneumonia'],
            mode='lines',
            name='Pneumonia',
            line=dict(color='#ef4444', width=2)
        ),
        row=2, col=1
    )
    
    fig_ts.add_trace(
        go.Scatter(
            x=county_timeseries['year_month'],
            y=county_timeseries['total_tb'],
            mode='lines',
            name='TB',
            line=dict(color='#10b981', width=2)
        ),
        row=2, col=1
    )
    
    fig_ts.update_layout(
        template='plotly_white',
        height=500,
        hovermode='x unified'
    )
    
    st.plotly_chart(fig_ts, use_container_width=True)

def render_hotspot_analysis(data):
    """Render hotspot analysis tab"""
    st.markdown("### 🔥 Hotspot Identification")
    
    # Hotspot criteria configuration
    col1, col2 = st.columns(2)
    
    with col1:
        pm25_threshold = st.slider(
            "PM2.5 Threshold Percentile",
            min_value=50,
            max_value=95,
            value=75,
            step=5
        )
    
    with col2:
        health_threshold = st.slider(
            "Health Burden Threshold Percentile",
            min_value=50,
            max_value=95,
            value=75,
            step=5
        )
    
    # Identify hotspots
    pm25_cutoff = data['avg_pm2_5_calibrated'].quantile(pm25_threshold/100)
    pneumonia_cutoff = data['total_pneumonia'].quantile(health_threshold/100)
    tb_cutoff = data['total_tb'].quantile(health_threshold/100)
    
    hotspots = data[
        (data['avg_pm2_5_calibrated'] > pm25_cutoff) |
        (data['total_pneumonia'] > pneumonia_cutoff) |
        (data['total_tb'] > tb_cutoff)
    ].copy()
    
    # Classify hotspot types
    hotspots['hotspot_type'] = 'None'
    hotspots.loc[hotspots['avg_pm2_5_calibrated'] > pm25_cutoff, 'hotspot_type'] = 'PM2.5'
    hotspots.loc[
        (hotspots['total_pneumonia'] > pneumonia_cutoff) | 
        (hotspots['total_tb'] > tb_cutoff), 'hotspot_type'
    ] = 'Health'
    hotspots.loc[
        (hotspots['avg_pm2_5_calibrated'] > pm25_cutoff) & 
        ((hotspots['total_pneumonia'] > pneumonia_cutoff) | (hotspots['total_tb'] > tb_cutoff)), 
        'hotspot_type'
    ] = 'Both'
    
    # Display hotspot statistics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Hotspots", len(hotspots))
    
    with col2:
        st.metric("PM2.5 Hotspots", (hotspots['hotspot_type'].isin(['PM2.5', 'Both'])).sum())
    
    with col3:
        st.metric("Health Hotspots", (hotspots['hotspot_type'].isin(['Health', 'Both'])).sum())
    
    if len(hotspots) > 0:
        # Hotspot distribution visualization
        fig_hotspot = px.sunburst(
            hotspots,
            path=['county', 'hotspot_type'],
            title='Hotspot Distribution by County and Type'
        )
        
        fig_hotspot.update_layout(height=400)
        st.plotly_chart(fig_hotspot, use_container_width=True)
        
        # Hotspot timeline
        st.markdown("### Hotspot Evolution Over Time")
        
        hotspot_timeline = hotspots.groupby(['year_month', 'hotspot_type']).size().reset_index(name='count')
        
        fig_timeline = px.area(
            hotspot_timeline,
            x='year_month',
            y='count',
            color='hotspot_type',
            title='Hotspot Frequency Timeline'
        )
        
        fig_timeline.update_layout(
            template='plotly_white',
            height=350
        )
        
        st.plotly_chart(fig_timeline, use_container_width=True)
    else:
        st.info("No hotspots identified with current thresholds")

def render_vulnerability_assessment(county_stats):
    """Render vulnerability assessment tab"""
    st.markdown("### 📊 Vulnerability Assessment")
    
    # Vulnerability components configuration
    st.markdown("#### Vulnerability Index Components")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        pm25_weight = st.slider("PM2.5 Weight", 0.0, 1.0, 0.4, 0.1)
    
    with col2:
        pneumonia_weight = st.slider("Pneumonia Weight", 0.0, 1.0, 0.3, 0.1)
    
    with col3:
        tb_weight = st.slider("TB Weight", 0.0, 1.0, 0.2, 0.1)
    
    with col4:
        density_weight = st.slider("Population Weight", 0.0, 1.0, 0.1, 0.1)
    
    # Normalize weights
    total_weight = pm25_weight + pneumonia_weight + tb_weight + density_weight
    if total_weight > 0:
        pm25_weight /= total_weight
        pneumonia_weight /= total_weight
        tb_weight /= total_weight
        density_weight /= total_weight
    
    # Recalculate vulnerability index
    county_stats['custom_vulnerability'] = (
        county_stats['avg_pm2_5_calibrated_mean'] / county_stats['avg_pm2_5_calibrated_mean'].max() * pm25_weight +
        county_stats['total_pneumonia_sum'] / county_stats['total_pneumonia_sum'].max() * pneumonia_weight +
        county_stats['total_tb_sum'] / county_stats['total_tb_sum'].max() * tb_weight +
        county_stats['population_density_mean'] / county_stats['population_density_mean'].max() * density_weight
    )
    
    # Vulnerability ranking
    vulnerability_ranking = county_stats[['custom_vulnerability']].sort_values('custom_vulnerability', ascending=False)
    vulnerability_ranking['Rank'] = range(1, len(vulnerability_ranking) + 1)
    vulnerability_ranking['Category'] = pd.cut(
        vulnerability_ranking['custom_vulnerability'],
        bins=[0, 0.33, 0.66, 1.0],
        labels=['Low', 'Medium', 'High']
    )
    
    # Display vulnerability chart
    fig_vuln = px.bar(
        vulnerability_ranking.reset_index(),
        x='county',
        y='custom_vulnerability',
        color='Category',
        color_discrete_map={'Low': '#10b981', 'Medium': '#f59e0b', 'High': '#ef4444'},
        title='County Vulnerability Index'
    )
    
    fig_vuln.update_layout(
        template='plotly_white',
        height=400
    )
    
    st.plotly_chart(fig_vuln, use_container_width=True)
    
    # Vulnerability matrix
    st.markdown("### Vulnerability Matrix")
    
    fig_matrix = px.scatter(
        county_stats.reset_index(),
        x='avg_pm2_5_calibrated_mean',
        y='total_pneumonia_sum',
        size='population_density_mean',
        color='custom_vulnerability',
        color_continuous_scale='RdYlGn_r',
        hover_data=['county', 'total_tb_sum'],
        title='Multi-dimensional Vulnerability Assessment',
        labels={
            'avg_pm2_5_calibrated_mean': 'Average PM2.5 (μg/m³)',
            'total_pneumonia_sum': 'Total Pneumonia Cases'
        }
    )
    
    # Add quadrant lines
    fig_matrix.add_hline(
        y=county_stats['total_pneumonia_sum'].median(), 
        line_dash="dash", 
        line_color="gray"
    )
    fig_matrix.add_vline(
        x=county_stats['avg_pm2_5_calibrated_mean'].median(), 
        line_dash="dash", 
        line_color="gray"
    )
    
    fig_matrix.update_layout(
        template='plotly_white',
        height=400
    )
    
    st.plotly_chart(fig_matrix, use_container_width=True)

def render_priority_areas(county_stats):
    """Render priority areas tab"""
    st.markdown("### 🎯 Priority Areas for Intervention")
    
    # Priority criteria configuration
    st.markdown("#### Define Priority Criteria")
    
    col1, col2 = st.columns(2)
    
    with col1:
        priority_metric = st.selectbox(
            "Primary Priority Metric",
            options=['Vulnerability Index', 'PM2.5 Levels', 'Health Burden', 'Population Density']
        )
    
    with col2:
        n_priority = st.slider(
            "Number of Priority Counties",
            min_value=1,
            max_value=len(county_stats),
            value=min(3, len(county_stats))
        )
    
    # Determine priority areas
    if priority_metric == 'Vulnerability Index':
        priority_col = 'vulnerability_index'
    elif priority_metric == 'PM2.5 Levels':
        priority_col = 'avg_pm2_5_calibrated_mean'
    elif priority_metric == 'Health Burden':
        county_stats