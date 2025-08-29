"""
Data Explorer Page for Streamlit Application
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
from utils.session_state import get_data
from utils.helpers import format_number, create_correlation_heatmap

def render_data_explorer():
    """Render the data explorer page"""
    st.title("📊 Data Explorer")
    st.markdown("Explore and analyze the air quality and health datasets in detail")
    
    # Load data
    data = get_data()
    
    # Data filters section
    filtered_data = create_filters(data)
    
    # Summary statistics
    display_summary_stats(filtered_data)
    
    # Data visualization tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Distributions", "📈 Time Series", "🔗 Relationships", "📋 Raw Data"])
    
    with tab1:
        render_distributions_tab(filtered_data)
    
    with tab2:
        render_time_series_tab(filtered_data)
    
    with tab3:
        render_relationships_tab(filtered_data)
    
    with tab4:
        render_raw_data_tab(filtered_data)

def create_filters(data):
    """Create and apply data filters"""
    st.markdown("### 🔍 Data Filters")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        selected_counties = st.multiselect(
            "Select Counties",
            options=data['county'].unique(),
            default=data['county'].unique()
        )
    
    with col2:
        min_date = data['year_month'].min()
        max_date = data['year_month'].max()
        date_range = st.date_input(
            "Date Range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date
        )
    
    with col3:
        pm25_min = float(data['avg_pm2_5_calibrated'].min())
        pm25_max = float(data['avg_pm2_5_calibrated'].max())
        pm25_range = st.slider(
            "PM2.5 Range (μg/m³)",
            min_value=pm25_min,
            max_value=pm25_max,
            value=(pm25_min, pm25_max)
        )
    
    with col4:
        health_metric = st.selectbox(
            "Health Metric Focus",
            options=['Both', 'Pneumonia', 'TB']
        )
    
    # Apply filters
    filtered_data = data[
        (data['county'].isin(selected_counties)) &
        (data['year_month'] >= pd.Timestamp(date_range[0])) &
        (data['year_month'] <= pd.Timestamp(date_range[1])) &
        (data['avg_pm2_5_calibrated'] >= pm25_range[0]) &
        (data['avg_pm2_5_calibrated'] <= pm25_range[1])
    ].copy()
    
    return filtered_data

def display_summary_stats(data):
    """Display summary statistics"""
    st.markdown("### 📈 Summary Statistics")
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Records", format_number(len(data)))
    
    with col2:
        st.metric("Avg PM2.5", f"{data['avg_pm2_5_calibrated'].mean():.1f}")
    
    with col3:
        st.metric("Total Pneumonia", format_number(data['total_pneumonia'].sum()))
    
    with col4:
        st.metric("Total TB", format_number(data['total_tb'].sum()))
    
    with col5:
        st.metric("Counties", data['county'].nunique())

def render_distributions_tab(data):
    """Render distributions analysis tab"""
    col1, col2 = st.columns(2)
    
    with col1:
        # PM2.5 distribution
        fig_hist = px.histogram(
            data,
            x='avg_pm2_5_calibrated',
            nbins=30,
            title='PM2.5 Distribution',
            labels={'avg_pm2_5_calibrated': 'PM2.5 (μg/m³)'}
        )
        fig_hist.update_layout(template='plotly_white', height=350)
        st.plotly_chart(fig_hist, use_container_width=True)
    
    with col2:
        # PM2.5 by county boxplot
        fig_box = px.box(
            data,
            x='county',
            y='avg_pm2_5_calibrated',
            title='PM2.5 by County',
            labels={'avg_pm2_5_calibrated': 'PM2.5 (μg/m³)'}
        )
        fig_box.update_layout(template='plotly_white', height=350)
        st.plotly_chart(fig_box, use_container_width=True)
    
    # Health metrics violin plots
    col1, col2 = st.columns(2)
    
    with col1:
        fig_violin1 = px.violin(
            data,
            x='county',
            y='total_pneumonia',
            title='Pneumonia Cases Distribution',
            box=True
        )
        fig_violin1.update_layout(template='plotly_white', height=350)
        st.plotly_chart(fig_violin1, use_container_width=True)
    
    with col2:
        fig_violin2 = px.violin(
            data,
            x='county',
            y='total_tb',
            title='TB Cases Distribution',
            box=True
        )
        fig_violin2.update_layout(template='plotly_white', height=350)
        st.plotly_chart(fig_violin2, use_container_width=True)

def render_time_series_tab(data):
    """Render time series analysis tab"""
    st.markdown("#### Time Series Analysis")
    
    # Aggregation level selector
    agg_level = st.radio(
        "Aggregation Level",
        options=['Monthly', 'Quarterly', 'Yearly'],
        horizontal=True
    )
    
    # Prepare aggregated data
    if agg_level == 'Monthly':
        ts_data = data.groupby('year_month').mean().reset_index()
        x_col = 'year_month'
    elif agg_level == 'Quarterly':
        data['quarter_year'] = data['year'].astype(str) + '-Q' + data['quarter'].astype(str)
        ts_data = data.groupby('quarter_year').mean().reset_index()
        x_col = 'quarter_year'
    else:  # Yearly
        ts_data = data.groupby('year').mean().reset_index()
        x_col = 'year'
    
    # Variable selection
    variables = st.multiselect(
        "Select Variables to Plot",
        options=['avg_pm2_5_calibrated', 'total_pneumonia', 'total_tb', 'temperature', 'humidity'],
        default=['avg_pm2_5_calibrated', 'total_pneumonia']
    )
    
    if variables:
        # Create subplots
        fig_ts = make_subplots(
            rows=len(variables),
            cols=1,
            subplot_titles=variables,
            shared_xaxes=True
        )
        
        for i, var in enumerate(variables, 1):
            fig_ts.add_trace(
                go.Scatter(
                    x=ts_data[x_col],
                    y=ts_data[var],
                    name=var.replace('_', ' ').title(),
                    mode='lines+markers'
                ),
                row=i, col=1
            )
        
        fig_ts.update_layout(
            height=200*len(variables),
            template='plotly_white',
            showlegend=True
        )
        st.plotly_chart(fig_ts, use_container_width=True)

def render_relationships_tab(data):
    """Render relationships analysis tab"""
    st.markdown("#### Relationship Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        x_var = st.selectbox(
            "X Variable",
            options=data.select_dtypes(include=[np.number]).columns,
            index=2 if len(data.columns) > 2 else 0
        )
    
    with col2:
        y_var = st.selectbox(
            "Y Variable",
            options=data.select_dtypes(include=[np.number]).columns,
            index=3 if len(data.columns) > 3 else 0
        )
    
    # Scatter plot with trendline
    fig_scatter = px.scatter(
        data,
        x=x_var,
        y=y_var,
        color='county',
        size='population_density' if 'population_density' in data.columns else None,
        trendline='ols',
        title=f'{x_var} vs {y_var}'
    )
    fig_scatter.update_layout(template='plotly_white', height=400)
    st.plotly_chart(fig_scatter, use_container_width=True)
    
    # Correlation matrix
    st.markdown("#### Correlation Matrix")
    
    numeric_cols = data.select_dtypes(include=[np.number]).columns
    selected_cols = st.multiselect(
        "Select variables for correlation analysis",
        options=numeric_cols.tolist(),
        default=numeric_cols[:5].tolist() if len(numeric_cols) >= 5 else numeric_cols.tolist()
    )
    
    if selected_cols:
        fig_corr = create_correlation_heatmap(data, selected_cols)
        st.plotly_chart(fig_corr, use_container_width=True)

def render_raw_data_tab(data):
    """Render raw data view tab"""
    st.markdown("#### Raw Data View")
    
    # Data display options
    col1, col2, col3 = st.columns(3)
    
    with col1:
        show_cols = st.multiselect(
            "Select Columns",
            options=data.columns.tolist(),
            default=data.columns.tolist()[:6]
        )
    
    with col2:
        sort_by = st.selectbox(
            "Sort by",
            options=show_cols if show_cols else ['year_month']
        )
    
    with col3:
        sort_order = st.radio(
            "Order",
            options=['Ascending', 'Descending'],
            horizontal=True
        )
    
    # Display data
    if show_cols:
        display_data = data[show_cols].sort_values(
            sort_by,
            ascending=(sort_order == 'Ascending')
        )
    else:
        display_data = data
    
    # Show dataframe
    st.dataframe(
        display_data,
        use_container_width=True,
        height=400
    )
    
    # Download button
    csv = display_data.to_csv(index=False)
    st.download_button(
        label="📥 Download Data as CSV",
        data=csv,
        file_name=f"air_quality_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv"
    )