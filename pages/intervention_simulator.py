"""
Intervention Simulator Page for Streamlit Application
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from utils.session_state import get_data, save_to_session, get_from_session
from utils.helpers import (
    get_scenario_params, 
    calculate_health_impact, 
    format_number,
    sigmoid_implementation
)

def render_intervention_simulator():
    """Render the intervention simulator page"""
    st.title("🎯 Intervention Simulator")
    st.markdown("Simulate different air quality interventions and assess their potential impact")
    
    # Load data
    data = get_data()
    
    # Main content columns
    col1, col2 = st.columns([1, 2])
    
    with col1:
        scenario_config = configure_scenario()
    
    with col2:
        if st.button("🚀 Run Simulation", type="primary"):
            results = run_simulation(data, scenario_config)
            save_to_session('last_simulation', results)
            display_simulation_results(results)
        elif get_from_session('last_simulation'):
            display_simulation_results(get_from_session('last_simulation'))
    
    # Scenario comparison section
    st.markdown("### 📊 Scenario Comparison")
    display_scenario_comparison(data)

def configure_scenario():
    """Configure intervention scenario parameters"""
    st.markdown("#### 🔧 Configure Intervention Scenario")
    
    # Scenario selection
    scenario_options = list(get_scenario_params().keys()) + ["Custom Scenario"]
    scenario = st.selectbox("Choose Intervention", options=scenario_options)
    
    # Get parameters
    if scenario == "Custom Scenario":
        st.markdown("#### Custom Parameters")
        
        pm25_reduction = st.slider(
            "PM2.5 Reduction (%)",
            min_value=0,
            max_value=60,
            value=30,
            step=5
        )
        
        cost_factor = st.slider(
            "Cost Factor",
            min_value=1.0,
            max_value=10.0,
            value=4.0,
            step=0.5
        )
        
        implementation_time = st.slider(
            "Implementation Time (months)",
            min_value=0,
            max_value=60,
            value=24,
            step=6
        )
        
        sustainability = st.slider(
            "Sustainability Score",
            min_value=0.0,
            max_value=1.0,
            value=0.7,
            step=0.1
        )
        
        params = {
            "reduction": pm25_reduction,
            "cost": cost_factor,
            "time": implementation_time,
            "sustainability": sustainability
        }
    else:
        params = get_scenario_params()[scenario]
        
        # Display parameters
        st.info(f"""
        **PM2.5 Reduction:** {params["reduction"]}%  
        **Cost Factor:** {params["cost"]}x baseline  
        **Implementation Time:** {params["time"]} months  
        **Sustainability:** {params["sustainability"]:.1f}
        """)
    
    # Advanced settings
    with st.expander("⚙️ Advanced Settings"):
        uncertainty_bounds = st.checkbox("Include Uncertainty Bounds", value=True)
        confidence_level = st.slider("Confidence Level", 0.8, 0.99, 0.95)
        projection_years = st.slider("Projection Period (years)", 1, 10, 5)
        
        params['uncertainty'] = uncertainty_bounds
        params['confidence'] = confidence_level
        params['projection_years'] = projection_years
    
    params['name'] = scenario
    return params

def run_simulation(data, config):
    """Run intervention simulation"""
    # Calculate baseline metrics
    baseline_pm25 = data['avg_pm2_5_calibrated'].mean()
    reduced_pm25 = baseline_pm25 * (1 - config['reduction']/100)
    
    # Calculate health impacts
    health_impact = calculate_health_impact(baseline_pm25, reduced_pm25)
    
    # Calculate cases prevented
    total_pneumonia = data['total_pneumonia'].sum()
    total_tb = data['total_tb'].sum()
    
    pneumonia_prevented = total_pneumonia * abs(health_impact['pneumonia_change_pct']) / 100
    tb_prevented = total_tb * abs(health_impact['tb_change_pct']) / 100
    
    # ROI calculation
    total_prevented = pneumonia_prevented + tb_prevented
    roi = (total_prevented * 1000) / (config['cost'] * 1000000) * 100
    
    # Generate implementation timeline
    months = np.arange(0, config['time'] + 1)
    implementation_curve = sigmoid_implementation(len(months), config['time'])
    pm25_timeline = baseline_pm25 * (1 - implementation_curve * config['reduction']/100)
    
    return {
        'config': config,
        'baseline_pm25': baseline_pm25,
        'reduced_pm25': reduced_pm25,
        'pm25_change': reduced_pm25 - baseline_pm25,
        'pneumonia_prevented': pneumonia_prevented,
        'tb_prevented': tb_prevented,
        'total_prevented': total_prevented,
        'roi': roi,
        'timeline_months': months,
        'timeline_pm25': pm25_timeline,
        'implementation_curve': implementation_curve
    }

def display_simulation_results(results):
    """Display simulation results"""
    st.markdown("#### Simulation Results")
    st.success("✅ Simulation Complete!")
    
    # Results metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Final PM2.5",
            f"{results['reduced_pm25']:.1f} μg/m³",
            f"{results['pm25_change']:.1f} μg/m³"
        )
    
    with col2:
        st.metric(
            "Pneumonia Cases Prevented",
            format_number(results['pneumonia_prevented']),
            f"{results['pneumonia_prevented']/results['total_prevented']*100:.0f}% of total"
        )
    
    with col3:
        st.metric(
            "TB Cases Prevented",
            format_number(results['tb_prevented']),
            f"{results['tb_prevented']/results['total_prevented']*100:.0f}% of total"
        )
    
    with col4:
        st.metric(
            "ROI",
            f"{results['roi']:.1f}%",
            "Cost-effective" if results['roi'] > 50 else "Review needed"
        )
    
    # Implementation timeline plot
    st.markdown("##### Implementation Timeline")
    
    fig_timeline = go.Figure()
    
    # Main PM2.5 trajectory
    fig_timeline.add_trace(go.Scatter(
        x=results['timeline_months'],
        y=results['timeline_pm25'],
        mode='lines',
        name='PM2.5 Level',
        fill='tonexty',
        line=dict(color='#3b82f6', width=3)
    ))
    
    # Add uncertainty bounds if configured
    if results['config'].get('uncertainty', False):
        confidence = results['config'].get('confidence', 0.95)
        std_dev = np.std(results['timeline_pm25']) * 0.2
        z_score = 1.96 if confidence == 0.95 else 2.58
        
        upper_bound = results['timeline_pm25'] + z_score * std_dev
        lower_bound = results['timeline_pm25'] - z_score * std_dev
        
        fig_timeline.add_trace(go.Scatter(
            x=results['timeline_months'],
            y=upper_bound,
            mode='lines',
            name=f'Upper Bound ({confidence*100:.0f}% CI)',
            line=dict(color='rgba(59, 130, 246, 0.3)', dash='dash')
        ))
        
        fig_timeline.add_trace(go.Scatter(
            x=results['timeline_months'],
            y=lower_bound,
            mode='lines',
            name=f'Lower Bound ({confidence*100:.0f}% CI)',
            line=dict(color='rgba(59, 130, 246, 0.3)', dash='dash'),
            fill='tonexty',
            fillcolor='rgba(59, 130, 246, 0.1)'
        ))
    
    # Add WHO guideline
    fig_timeline.add_hline(
        y=25,
        line_dash="dash",
        line_color="red",
        annotation_text="WHO Guideline (25 μg/m³)"
    )
    
    fig_timeline.update_layout(
        title="PM2.5 Reduction Over Implementation Period",
        xaxis_title="Months",
        yaxis_title="PM2.5 (μg/m³)",
        template='plotly_white',
        height=400,
        hovermode='x unified'
    )
    
    st.plotly_chart(fig_timeline, use_container_width=True)

def display_scenario_comparison(data):
    """Display comparison of all scenarios"""
    scenarios = get_scenario_params()
    
    # Calculate metrics for each scenario
    comparison_data = []
    baseline_pm25 = data['avg_pm2_5_calibrated'].mean()
    total_pneumonia = data['total_pneumonia'].sum()
    total_tb = data['total_tb'].sum()
    
    for name, params in scenarios.items():
        reduced_pm25 = baseline_pm25 * (1 - params["reduction"]/100)
        health_impact = calculate_health_impact(baseline_pm25, reduced_pm25)
        
        pneumonia_prevented = total_pneumonia * abs(health_impact['pneumonia_change_pct']) / 100
        tb_prevented = total_tb * abs(health_impact['tb_change_pct']) / 100
        total_prevented = pneumonia_prevented + tb_prevented
        
        comparison_data.append({
            'Scenario': name.replace(' (No Intervention)', ''),
            'PM2.5 Reduction (%)': params["reduction"],
            'Cost Factor': params["cost"],
            'Implementation (months)': params["time"],
            'Cases Prevented': total_prevented,
            'Cost per Case': params["cost"] * 1000000 / total_prevented if total_prevented > 0 else 0
        })
    
    comparison_df = pd.DataFrame(comparison_data)
    
    # Interactive comparison chart
    fig_comparison = px.scatter(
        comparison_df,
        x='Cost Factor',
        y='PM2.5 Reduction (%)',
        size='Cases Prevented',
        color='Scenario',
        hover_data=['Implementation (months)', 'Cost per Case'],
        title='Intervention Scenarios Comparison',
        size_max=50
    )
    
    # Add efficient frontier
    efficient_scenarios = comparison_df.nlargest(3, 'PM2.5 Reduction (%)')
    fig_comparison.add_trace(go.Scatter(
        x=efficient_scenarios['Cost Factor'],
        y=efficient_scenarios['PM2.5 Reduction (%)'],
        mode='lines',
        name='Efficient Frontier',
        line=dict(dash='dash', color='gray')
    ))
    
    fig_comparison.update_layout(
        template='plotly_white',
        height=400
    )
    
    st.plotly_chart(fig_comparison, use_container_width=True)
    
    # Scenario details table
    st.markdown("### 📋 Detailed Scenario Analysis")
    
    # Format the dataframe for display
    display_df = comparison_df.copy()
    display_df['Cases Prevented'] = display_df['Cases Prevented'].apply(lambda x: f"{x:,.0f}")
    display_df['Cost per Case'] = display_df['Cost per Case'].apply(lambda x: f"${x:,.0f}")
    
    st.dataframe(
        display_df.style.background_gradient(
            subset=['PM2.5 Reduction (%)'],
            cmap='Greens'
        ).background_gradient(
            subset=['Cost Factor'],
            cmap='Reds_r'
        ),
        use_container_width=True
    )