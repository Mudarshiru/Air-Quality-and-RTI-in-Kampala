"""
Simplified Dashboard Page for Kampala TB Analysis
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from utils.simplified_session_state import get_data, get_baseline_metrics
from utils.helpers import create_gauge_chart, format_number

def render_dashboard():
    """Render the main dashboard page for Kampala TB analysis"""
    
    # Hero section
    st.markdown("""
    <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                padding: 40px; border-radius: 20px; margin-bottom: 30px;'>
        <h1 style='color: white; margin: 0; border: none;'>Kampala Air Quality and TB Analysis</h1>
        <p style='color: rgba(255,255,255,0.9); font-size: 18px; margin-top: 10px;'>
            Analyzing the relationship between PM2.5 air pollution and tuberculosis cases in Kampala
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Load data
    data = get_data()
    baseline = get_baseline_metrics(data)
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        avg_pm25 = baseline['baseline_pm25']
        st.metric(
            "Average PM2.5",
            f"{avg_pm25:.1f} μg/m³",
            f"{avg_pm25 - 25:.1f} vs WHO",
            delta_color="inverse"
        )
    
    with col2:
        total_tb = baseline['total_tb_cases']
        st.metric(
            "Total TB Cases",
            format_number(total_tb),
            f"Avg: {baseline['baseline_tb']:.1f}/week"
        )
    
    with col3:
        correlation = baseline['correlation']
        st.metric(
            "PM2.5-TB Correlation",
            f"{correlation:.3f}",
            "Positive" if correlation > 0 else "Negative"
        )
    
    with col4:
        st.metric(
            "Data Period",
            baseline['n_records'],
            baseline['date_range']
        )
    
    # Main dashboard tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📈 Trends", "📊 Patterns", "🔬 Analysis", "💊 Health Impact"])
    
    with tab1:
        render_trends_tab(data)
    
    with tab2:
        render_patterns_tab(data)
    
    with tab3:
        render_analysis_tab(data)
    
    with tab4:
        render_health_impact_tab(data, baseline)

def render_trends_tab(data):
    """Render trends analysis tab"""
    st.markdown("### Time Series Analysis")
    
    # Create time series plot with subplots
    fig = make_subplots(
        rows=3, cols=1,
        subplot_titles=('PM2.5 Levels', 'TB Cases', 'Weather Conditions'),
        shared_xaxes=True,
        vertical_spacing=0.1,
        row_heights=[0.35, 0.35, 0.3]
    )
    
    # PM2.5 time series
    fig.add_trace(
        go.Scatter(
            x=data['date'],
            y=data['pm2_5'],
            mode='lines',
            name='PM2.5',
            line=dict(color='#3b82f6', width=2)
        ),
        row=1, col=1
    )
    
    # Add WHO guideline
    fig.add_hline(y=25, line_dash="dash", line_color="red",
                  annotation_text="WHO Guideline", row=1, col=1)
    
    # TB cases time series
    fig.add_trace(
        go.Scatter(
            x=data['date'],
            y=data['TB'],
            mode='lines',
            name='TB Cases',
            line=dict(color='#10b981', width=2)
        ),
        row=2, col=1
    )
    
    # Temperature
    fig.add_trace(
        go.Scatter(
            x=data['date'],
            y=data['avgtemp'],
            mode='lines',
            name='Temperature',
            line=dict(color='#f59e0b', width=1.5)
        ),
        row=3, col=1
    )
    
    # Humidity (on secondary y-axis)
    fig.add_trace(
        go.Scatter(
            x=data['date'],
            y=data['avghumidity'],
            mode='lines',
            name='Humidity',
            line=dict(color='#06b6d4', width=1.5),
            yaxis='y4'
        ),
        row=3, col=1
    )
    
    # Update layout
    fig.update_xaxes(title_text="Date", row=3, col=1)
    fig.update_yaxes(title_text="PM2.5 (μg/m³)", row=1, col=1)
    fig.update_yaxes(title_text="TB Cases", row=2, col=1)
    fig.update_yaxes(title_text="Temperature (°C)", row=3, col=1)
    
    fig.update_layout(
        height=700,
        template='plotly_white',
        hovermode='x unified',
        showlegend=True,
        legend=dict(x=1.05, y=1)
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Summary statistics
    col1, col2 = st.columns(2)
    
    with col1:
        st.info(f"""
        **PM2.5 Statistics**
        - Mean: {data['pm2_5'].mean():.1f} μg/m³
        - Std Dev: {data['pm2_5'].std():.1f} μg/m³
        - Min: {data['pm2_5'].min():.1f} μg/m³
        - Max: {data['pm2_5'].max():.1f} μg/m³
        """)
    
    with col2:
        st.info(f"""
        **TB Statistics**
        - Total Cases: {data['TB'].sum()}
        - Mean: {data['TB'].mean():.1f} cases/week
        - Std Dev: {data['TB'].std():.1f}
        - Max Weekly: {data['TB'].max()}
        """)

def render_patterns_tab(data):
    """Render patterns analysis tab"""
    st.markdown("### Seasonal and Monthly Patterns")
    
    # Calculate monthly statistics
    data['month_name'] = pd.to_datetime(data['date']).dt.strftime('%B')
    monthly_stats = data.groupby('month').agg({
        'pm2_5': ['mean', 'std'],
        'TB': ['mean', 'sum'],
        'avgtemp': 'mean',
        'avghumidity': 'mean'
    }).round(2)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # PM2.5 by month
        fig_pm25 = go.Figure()
        fig_pm25.add_trace(go.Bar(
            x=list(range(1, 13)),
            y=monthly_stats['pm2_5']['mean'],
            error_y=dict(type='data', array=monthly_stats['pm2_5']['std']),
            marker_color='#3b82f6',
            name='PM2.5'
        ))
        fig_pm25.update_layout(
            title='Average PM2.5 by Month',
            xaxis_title='Month',
            yaxis_title='PM2.5 (μg/m³)',
            template='plotly_white',
            height=350
        )
        st.plotly_chart(fig_pm25, use_container_width=True)
    
    with col2:
        # TB cases by month
        fig_tb = go.Figure()
        fig_tb.add_trace(go.Bar(
            x=list(range(1, 13)),
            y=monthly_stats['TB']['sum'],
            marker_color='#10b981',
            name='TB Cases'
        ))
        fig_tb.update_layout(
            title='Total TB Cases by Month',
            xaxis_title='Month',
            yaxis_title='TB Cases',
            template='plotly_white',
            height=350
        )
        st.plotly_chart(fig_tb, use_container_width=True)
    
    # Correlation heatmap
    st.markdown("### Correlation Analysis")
    
    corr_vars = ['pm2_5', 'TB', 'avgtemp', 'avghumidity']
    corr_matrix = data[corr_vars].corr()
    
    fig_corr = px.imshow(
        corr_matrix,
        text_auto=True,
        color_continuous_scale='RdBu_r',
        title='Variable Correlations',
        labels=dict(x="Variable", y="Variable", color="Correlation")
    )
    fig_corr.update_layout(height=400, template='plotly_white')
    st.plotly_chart(fig_corr, use_container_width=True)
    
    # Seasonal comparison
    seasonal_stats = data.groupby('season').agg({
        'pm2_5': 'mean',
        'TB': 'mean',
        'avgtemp': 'mean',
        'avghumidity': 'mean'
    }).round(2)
    
    st.markdown("### Seasonal Comparison (Dry vs Wet)")
    st.dataframe(seasonal_stats.style.highlight_max(axis=0))

def render_analysis_tab(data):
    """Render detailed analysis tab"""
    st.markdown("### PM2.5 vs TB Relationship")
    
    # Scatter plot with regression line
    fig_scatter = px.scatter(
        data,
        x='pm2_5',
        y='TB',
        trendline='ols',
        title='PM2.5 vs TB Cases with Regression Line',
        labels={'pm2_5': 'PM2.5 (μg/m³)', 'TB': 'TB Cases'},
        color='season',
        hover_data=['date', 'avgtemp', 'avghumidity']
    )
    
    fig_scatter.update_layout(
        template='plotly_white',
        height=500
    )
    
    st.plotly_chart(fig_scatter, use_container_width=True)
    
    # Lag analysis
    st.markdown("### Lag Analysis")
    
    lag_correlations = []
    for lag in range(0, 9):
        lagged_pm25 = data['pm2_5'].shift(lag)
        corr = lagged_pm25.corr(data['TB'])
        lag_correlations.append({'Lag (weeks)': lag, 'Correlation': corr})
    
    lag_df = pd.DataFrame(lag_correlations)
    
    fig_lag = px.bar(
        lag_df,
        x='Lag (weeks)',
        y='Correlation',
        title='PM2.5-TB Correlation at Different Lag Periods',
        color='Correlation',
        color_continuous_scale='RdBu_r'
    )
    fig_lag.update_layout(template='plotly_white', height=350)
    st.plotly_chart(fig_lag, use_container_width=True)
    
    # Distribution analysis
    col1, col2 = st.columns(2)
    
    with col1:
        fig_dist_pm25 = px.histogram(
            data,
            x='pm2_5',
            nbins=30,
            title='PM2.5 Distribution',
            labels={'pm2_5': 'PM2.5 (μg/m³)', 'count': 'Frequency'}
        )
        fig_dist_pm25.add_vline(x=25, line_dash="dash", line_color="red",
                               annotation_text="WHO Guideline")
        fig_dist_pm25.update_layout(template='plotly_white', height=300)
        st.plotly_chart(fig_dist_pm25, use_container_width=True)
    
    with col2:
        fig_dist_tb = px.histogram(
            data,
            x='TB',
            nbins=20,
            title='TB Cases Distribution',
            labels={'TB': 'TB Cases', 'count': 'Frequency'}
        )
        fig_dist_tb.update_layout(template='plotly_white', height=300)
        st.plotly_chart(fig_dist_tb, use_container_width=True)

def render_health_impact_tab(data, baseline):
    """Render health impact analysis tab"""
    st.markdown("### Intervention Impact Simulation")
    
    # Intervention scenarios
    scenarios = {
        'Traffic Control': {'reduction': 0.25, 'cost': 2.5},
        'Green Spaces': {'reduction': 0.15, 'cost': 3.0},
        'Dust Control': {'reduction': 0.20, 'cost': 4.0},
        'Combined': {'reduction': 0.35, 'cost': 5.0}
    }
    
    # Calculate impacts
    cr_tb = 1.08  # 8% increase per 10 μg/m³
    
    results = []
    for name, params in scenarios.items():
        reduced_pm25 = baseline['baseline_pm25'] * (1 - params['reduction'])
        pm25_change = reduced_pm25 - baseline['baseline_pm25']
        
        relative_risk = cr_tb ** (pm25_change / 10)
        tb_prevented = baseline['total_tb_cases'] * (1 - relative_risk)
        
        results.append({
            'Scenario': name,
            'PM2.5 Reduction (%)': params['reduction'] * 100,
            'Final PM2.5': reduced_pm25,
            'TB Cases Prevented': tb_prevented,
            'Cost Factor': params['cost']
        })
    
    results_df = pd.DataFrame(results)
    
    # Display results
    col1, col2 = st.columns(2)
    
    with col1:
        fig_impact = px.scatter(
            results_df,
            x='PM2.5 Reduction (%)',
            y='TB Cases Prevented',
            size='Cost Factor',
            color='Scenario',
            title='Intervention Effectiveness',
            hover_data=['Final PM2.5']
        )
        fig_impact.update_layout(template='plotly_white', height=400)
        st.plotly_chart(fig_impact, use_container_width=True)
    
    with col2:
        fig_cost = px.bar(
            results_df,
            x='Scenario',
            y='TB Cases Prevented',
            color='Cost Factor',
            title='TB Cases Prevented by Scenario',
            color_continuous_scale='Viridis'
        )
        fig_cost.update_layout(template='plotly_white', height=400)
        st.plotly_chart(fig_cost, use_container_width=True)
    
    # Summary table
    st.markdown("### Intervention Scenario Details")
    st.dataframe(
        results_df.style.format({
            'PM2.5 Reduction (%)': '{:.1f}%',
            'Final PM2.5': '{:.1f} μg/m³',
            'TB Cases Prevented': '{:.0f}',
            'Cost Factor': '{:.1f}x'
        }).background_gradient(subset=['TB Cases Prevented'], cmap='Greens')
    )
    
    # ROI Analysis
    st.markdown("### Return on Investment")
    
    col1, col2, col3 = st.columns(3)
    
    best_scenario = results_df.loc[results_df['TB Cases Prevented'].idxmax()]
    
    with col1:
        st.metric(
            "Most Effective",
            best_scenario['Scenario'],
            f"{best_scenario['TB Cases Prevented']:.0f} cases prevented"
        )
    
    with col2:
        most_efficient = results_df.copy()
        most_efficient['Efficiency'] = most_efficient['TB Cases Prevented'] / most_efficient['Cost Factor']
        best_efficiency = most_efficient.loc[most_efficient['Efficiency'].idxmax()]
        st.metric(
            "Most Cost-Effective",
            best_efficiency['Scenario'],
            f"{best_efficiency['Efficiency']:.0f} cases/cost unit"
        )
    
    with col3:
        # Calculate years to WHO guideline
        years_to_who = 5 * (baseline['baseline_pm25'] - 25) / (baseline['baseline_pm25'] * 0.35)
        st.metric(
            "Years to WHO Target",
            f"{years_to_who:.1f}",
            "With combined intervention"
        )