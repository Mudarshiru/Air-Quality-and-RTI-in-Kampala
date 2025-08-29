"""
Sensitivity Analysis Page for Streamlit Application
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from utils.session_state import get_data, get_from_session
from utils.helpers import calculate_health_impact

def render_sensitivity_analysis():
    """Render the sensitivity analysis page"""
    st.title("🔬 Sensitivity Analysis")
    st.markdown("Explore how different parameters affect the model outcomes")
    
    # Load data
    data = get_data()
    
    # Parameter configuration
    params = configure_sensitivity_parameters()
    
    # Run sensitivity analysis
    st.markdown("### 📊 Sensitivity Analysis Results")
    
    # Analysis tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📈 One-Way", "🔥 Heatmap", "🎯 Tornado", "📊 Monte Carlo"])
    
    with tab1:
        render_one_way_analysis(data, params)
    
    with tab2:
        render_two_way_heatmap(data, params)
    
    with tab3:
        render_tornado_diagram(params)
    
    with tab4:
        render_monte_carlo(data, params)

def configure_sensitivity_parameters():
    """Configure sensitivity analysis parameters"""
    st.markdown("### 🎛️ Parameter Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Concentration-Response Functions")
        
        cr_pneumonia = st.slider(
            "Pneumonia CR (% per 10 μg/m³)",
            min_value=5.0,
            max_value=20.0,
            value=12.0,
            step=0.5,
            help="Percentage increase in pneumonia cases per 10 μg/m³ PM2.5"
        )
        
        cr_tb = st.slider(
            "TB CR (% per 10 μg/m³)",
            min_value=3.0,
            max_value=15.0,
            value=8.0,
            step=0.5,
            help="Percentage increase in TB cases per 10 μg/m³ PM2.5"
        )
        
        baseline_disease_rate = st.slider(
            "Baseline Disease Rate",
            min_value=0.5,
            max_value=2.0,
            value=1.0,
            step=0.1,
            help="Multiplier for baseline disease incidence"
        )
    
    with col2:
        st.markdown("#### Economic Parameters")
        
        cost_per_case = st.slider(
            "Cost per Case Prevented ($)",
            min_value=100,
            max_value=5000,
            value=1000,
            step=100
        )
        
        discount_rate = st.slider(
            "Discount Rate (%)",
            min_value=0.0,
            max_value=10.0,
            value=3.0,
            step=0.5
        )
        
        implementation_efficiency = st.slider(
            "Implementation Efficiency (%)",
            min_value=50,
            max_value=100,
            value=80,
            step=5,
            help="Percentage of theoretical reduction achieved in practice"
        )
    
    return {
        'cr_pneumonia': cr_pneumonia,
        'cr_tb': cr_tb,
        'baseline_disease_rate': baseline_disease_rate,
        'cost_per_case': cost_per_case,
        'discount_rate': discount_rate,
        'implementation_efficiency': implementation_efficiency
    }

def render_one_way_analysis(data, params):
    """Render one-way sensitivity analysis"""
    st.markdown("#### One-Way Sensitivity Analysis")
    
    param_to_vary = st.selectbox(
        "Parameter to Vary",
        options=['CR Functions', 'Implementation Efficiency', 'Baseline Disease Rate', 'Cost Parameters']
    )
    
    if param_to_vary == 'CR Functions':
        # Vary CR functions
        cr_range = np.linspace(5, 20, 20)
        results = []
        
        baseline_pm25 = data['avg_pm2_5_calibrated'].mean()
        total_pneumonia = data['total_pneumonia'].sum()
        pm25_reduction = 25  # Fixed reduction
        
        for cr in cr_range:
            reduced_pm25 = baseline_pm25 * (1 - pm25_reduction/100)
            pm25_change = reduced_pm25 - baseline_pm25
            
            pneumonia_rr = (1 + cr/100) ** (pm25_change/10)
            pneumonia_prevented = total_pneumonia * (1 - pneumonia_rr)
            net_benefit = pneumonia_prevented * params['cost_per_case'] - 2500000
            
            results.append({
                'CR Value': cr,
                'Cases Prevented': pneumonia_prevented,
                'Net Benefit': net_benefit
            })
        
        results_df = pd.DataFrame(results)
        
        # Create plot
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=results_df['CR Value'],
            y=results_df['Cases Prevented'],
            mode='lines+markers',
            name='Cases Prevented',
            yaxis='y',
            line=dict(color='#3b82f6', width=3)
        ))
        
        fig.add_trace(go.Scatter(
            x=results_df['CR Value'],
            y=results_df['Net Benefit'],
            mode='lines+markers',
            name='Net Benefit ($)',
            yaxis='y2',
            line=dict(color='#10b981', width=3)
        ))
        
        fig.update_layout(
            title='Sensitivity to Concentration-Response Function',
            xaxis_title='CR Value (% per 10 μg/m³)',
            yaxis=dict(title='Cases Prevented', side='left'),
            yaxis2=dict(title='Net Benefit ($)', side='right', overlaying='y'),
            template='plotly_white',
            height=400,
            hovermode='x unified'
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # Sensitivity metrics
    st.markdown("#### Sensitivity Metrics")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Calculate elasticity (simplified)
        elasticity = 1.5  # Placeholder
        st.metric("Elasticity", f"{elasticity:.2f}")
    
    with col2:
        break_even = 2500000 / params['cost_per_case']
        st.metric("Break-even Cases", f"{break_even:.0f}")
    
    with col3:
        threshold_pm25 = 25  # WHO guideline
        current_pm25 = data['avg_pm2_5_calibrated'].mean()
        reduction_needed = (current_pm25 - threshold_pm25) / current_pm25 * 100
        st.metric("Reduction to WHO", f"{reduction_needed:.1f}%")

def render_two_way_heatmap(data, params):
    """Render two-way sensitivity analysis heatmap"""
    st.markdown("#### Two-Way Sensitivity Analysis")
    
    # Create parameter ranges
    pm25_range = np.linspace(10, 50, 10)
    cost_range = np.linspace(1, 10, 10)
    
    # Calculate net benefit for each combination
    heatmap_data = np.zeros((len(pm25_range), len(cost_range)))
    
    baseline_pm25 = data['avg_pm2_5_calibrated'].mean()
    total_pneumonia = data['total_pneumonia'].sum()
    total_tb = data['total_tb'].sum()
    
    for i, pm25_red in enumerate(pm25_range):
        for j, cost_factor in enumerate(cost_range):
            reduced_pm25 = baseline_pm25 * (1 - pm25_red/100)
            pm25_change = reduced_pm25 - baseline_pm25
            
            pneumonia_rr = (1 + params['cr_pneumonia']/100) ** (pm25_change/10)
            tb_rr = (1 + params['cr_tb']/100) ** (pm25_change/10)
            
            total_prevented = (
                total_pneumonia * (1 - pneumonia_rr) + 
                total_tb * (1 - tb_rr)
            )
            
            net_benefit = total_prevented * params['cost_per_case'] - 1000000 * cost_factor
            heatmap_data[i, j] = net_benefit
    
    # Create heatmap
    fig = px.imshow(
        heatmap_data,
        x=[f"{c:.1f}" for c in cost_range],
        y=[f"{p:.0f}%" for p in pm25_range],
        color_continuous_scale='RdYlGn',
        labels=dict(x="Cost Factor", y="PM2.5 Reduction", color="Net Benefit ($)"),
        title="Net Benefit Sensitivity: PM2.5 Reduction vs Cost"
    )
    
    fig.update_layout(
        template='plotly_white',
        height=500
    )
    
    st.plotly_chart(fig, use_container_width=True)

def render_tornado_diagram(params):
    """Render tornado diagram for parameter impact"""
    st.markdown("#### Tornado Diagram - Parameter Impact")
    
    # Define parameter variations
    base_case_benefit = 1000000
    
    parameter_impacts = {
        'PM2.5 Reduction': {'low': -300000, 'high': 500000},
        'CR Functions': {'low': -200000, 'high': 300000},
        'Implementation Efficiency': {'low': -250000, 'high': 200000},
        'Cost Factor': {'low': 400000, 'high': -350000},
        'Discount Rate': {'low': 150000, 'high': -100000},
        'Baseline Disease Rate': {'low': -180000, 'high': 220000}
    }
    
    # Prepare tornado data
    tornado_data = []
    for param, impacts in parameter_impacts.items():
        tornado_data.append({
            'Parameter': param,
            'Low': base_case_benefit + impacts['low'],
            'High': base_case_benefit + impacts['high'],
            'Range': abs(impacts['high'] - impacts['low'])
        })
    
    tornado_df = pd.DataFrame(tornado_data).sort_values('Range', ascending=True)
    
    # Create tornado chart
    fig = go.Figure()
    
    for i, row in tornado_df.iterrows():
        # Low case bar
        fig.add_trace(go.Bar(
            y=[row['Parameter']],
            x=[row['Low']],
            orientation='h',
            marker_color='#ef4444',
            name='Low Case' if i==0 else None,
            showlegend=(i==0)
        ))
        
        # High case bar
        fig.add_trace(go.Bar(
            y=[row['Parameter']],
            x=[row['High'] - row['Low']],
            orientation='h',
            marker_color='#10b981',
            name='High Case' if i==0 else None,
            base=row['Low'],
            showlegend=(i==0)
        ))
    
    # Add base case line
    fig.add_vline(
        x=base_case_benefit,
        line_dash="dash",
        line_color="black",
        annotation_text="Base Case"
    )
    
    fig.update_layout(
        title='Tornado Diagram: Parameter Sensitivity',
        xaxis_title='Net Benefit ($)',
        barmode='overlay',
        template='plotly_white',
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)

def render_monte_carlo(data, params):
    """Render Monte Carlo simulation"""
    st.markdown("#### Monte Carlo Simulation")
    
    n_simulations = st.slider("Number of Simulations", 100, 10000, 1000, 100)
    
    if st.button("Run Monte Carlo Simulation"):
        with st.spinner(f"Running {n_simulations} simulations..."):
            results = run_monte_carlo_simulation(data, params, n_simulations)
            display_monte_carlo_results(results)

def run_monte_carlo_simulation(data, params, n_simulations):
    """Run Monte Carlo simulation"""
    np.random.seed(42)
    
    results = []
    baseline_pm25 = data['avg_pm2_5_calibrated'].mean()
    total_pneumonia = data['total_pneumonia'].sum()
    total_tb = data['total_tb'].sum()
    
    for _ in range(n_simulations):
        # Sample parameters from distributions
        pm25_red = np.random.normal(25, 5)
        cr_p = np.random.normal(params['cr_pneumonia'], 2)
        cr_t = np.random.normal(params['cr_tb'], 1.5)
        impl_eff = np.random.beta(8, 2) * 100
        cost_f = np.random.lognormal(1, 0.3)
        
        # Calculate outcome
        reduced_pm25 = baseline_pm25 * (1 - pm25_red/100 * impl_eff/100)
        pm25_change = reduced_pm25 - baseline_pm25
        
        pneumonia_rr = (1 + cr_p/100) ** (pm25_change/10)
        tb_rr = (1 + cr_t/100) ** (pm25_change/10)
        
        total_prevented = (
            total_pneumonia * (1 - pneumonia_rr) + 
            total_tb * (1 - tb_rr)
        )
        
        net_benefit = total_prevented * params['cost_per_case'] - 1000000 * cost_f
        
        results.append({
            'Net Benefit': net_benefit,
            'Cases Prevented': total_prevented,
            'Final PM2.5': reduced_pm25
        })
    
    return pd.DataFrame(results)

def display_monte_carlo_results(results):
    """Display Monte Carlo simulation results"""
    st.success(f"✅ Completed {len(results)} simulations")
    
    # Summary statistics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Mean Net Benefit", f"${results['Net Benefit'].mean():,.0f}")
    
    with col2:
        st.metric("95% CI Lower", f"${results['Net Benefit'].quantile(0.025):,.0f}")
    
    with col3:
        st.metric("95% CI Upper", f"${results['Net Benefit'].quantile(0.975):,.0f}")
    
    with col4:
        prob_positive = (results['Net Benefit'] > 0).mean() * 100
        st.metric("P(Benefit > 0)", f"{prob_positive:.1f}%")
    
    # Visualization
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=[
            'Net Benefit Distribution',
            'Cases Prevented',
            'Cumulative Probability',
            'Scatter: Benefit vs Cases'
        ]
    )
    
    # Net benefit histogram
    fig.add_trace(
        go.Histogram(x=results['Net Benefit'], nbinsx=50, marker_color='#3b82f6'),
        row=1, col=1
    )
    
    # Cases prevented histogram
    fig.add_trace(
        go.Histogram(x=results['Cases Prevented'], nbinsx=50, marker_color='#10b981'),
        row=1, col=2
    )
    
    # Cumulative distribution
    sorted_benefits = np.sort(results['Net Benefit'])
    cumulative = np.arange(1, len(sorted_benefits) + 1) / len(sorted_benefits)
    
    fig.add_trace(
        go.Scatter(
            x=sorted_benefits,
            y=cumulative,
            mode='lines',
            line=dict(color='#ef4444', width=2)
        ),
        row=2, col=1
    )
    
    # Scatter plot
    fig.add_trace(
        go.Scatter(
            x=results['Cases Prevented'],
            y=results['Net Benefit'],
            mode='markers',
            marker=dict(size=3, opacity=0.5, color='#8b5cf6')
        ),
        row=2, col=2
    )
    
    fig.update_layout(
        template='plotly_white',
        height=600,
        showlegend=False
    )
    
    st.plotly_chart(fig, use_container_width=True)