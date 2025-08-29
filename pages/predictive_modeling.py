"""
Predictive Modeling Page for Streamlit Application
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
from sklearn.preprocessing import StandardScaler
from utils.session_state import get_data, save_to_session, get_from_session
from utils.helpers import format_number

def render_predictive_modeling():
    """Render the predictive modeling page"""
    st.title("📈 Predictive Modeling")
    st.markdown("Build and evaluate predictive models for health outcome forecasting")
    
    # Load data
    data = get_data()
    
    # Model configuration section
    st.markdown("### 🔧 Model Configuration")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        target_variable = st.selectbox(
            "Target Variable",
            options=['total_pneumonia', 'total_tb', 'avg_pm2_5_calibrated']
        )
    
    with col2:
        model_type = st.selectbox(
            "Model Type",
            options=['Random Forest', 'Gradient Boosting', 'Linear Regression', 'Neural Network']
        )
    
    with col3:
        test_size = st.slider(
            "Test Set Size (%)",
            min_value=10,
            max_value=40,
            value=20,
            step=5
        )
    
    # Feature selection
    st.markdown("### 📊 Feature Selection")
    
    available_features = [col for col in data.select_dtypes(include=[np.number]).columns 
                         if col not in ['year_month', target_variable]]
    
    selected_features = st.multiselect(
        "Select Features",
        options=available_features,
        default=available_features[:min(5, len(available_features))]
    )
    
    # Train model button
    if st.button("🚀 Train Model", type="primary"):
        if not selected_features:
            st.error("Please select at least one feature")
        else:
            with st.spinner("Training model..."):
                model_results = train_model(
                    data, 
                    selected_features, 
                    target_variable, 
                    model_type, 
                    test_size
                )
                save_to_session('model_results', model_results)
                display_model_results(model_results)
    
    # Display previous results if available
    elif get_from_session('model_results'):
        display_model_results(get_from_session('model_results'))
    
    # Prediction section
    if get_from_session('trained_model'):
        st.markdown("---")
        st.markdown("### 🔮 Make Predictions")
        make_predictions_section()

def train_model(data, features, target, model_type, test_size_pct):
    """Train the selected model"""
    # Prepare data
    X = data[features].fillna(0)
    y = data[target].fillna(0)
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size_pct/100, random_state=42
    )
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Select and train model
    if model_type == 'Random Forest':
        model = RandomForestRegressor(n_estimators=100, random_state=42)
    elif model_type == 'Gradient Boosting':
        model = GradientBoostingRegressor(n_estimators=100, random_state=42)
    elif model_type == 'Linear Regression':
        model = LinearRegression()
    else:  # Neural Network
        model = MLPRegressor(hidden_layer_sizes=(100, 50), max_iter=1000, random_state=42)
    
    model.fit(X_train_scaled, y_train)
    
    # Make predictions
    y_pred_train = model.predict(X_train_scaled)
    y_pred_test = model.predict(X_test_scaled)
    
    # Calculate metrics
    train_mse = mean_squared_error(y_train, y_pred_train)
    test_mse = mean_squared_error(y_test, y_pred_test)
    train_r2 = r2_score(y_train, y_pred_train)
    test_r2 = r2_score(y_test, y_pred_test)
    train_mae = mean_absolute_error(y_train, y_pred_train)
    test_mae = mean_absolute_error(y_test, y_pred_test)
    
    # Store model in session state
    save_to_session('trained_model', model)
    save_to_session('scaler', scaler)
    save_to_session('model_features', features)
    save_to_session('target_variable', target)
    
    return {
        'model': model,
        'model_type': model_type,
        'features': features,
        'target': target,
        'X_train': X_train,
        'X_test': X_test,
        'y_train': y_train,
        'y_test': y_test,
        'y_pred_train': y_pred_train,
        'y_pred_test': y_pred_test,
        'train_mse': train_mse,
        'test_mse': test_mse,
        'train_r2': train_r2,
        'test_r2': test_r2,
        'train_mae': train_mae,
        'test_mae': test_mae
    }

def display_model_results(results):
    """Display model training results"""
    st.success("✅ Model Training Complete!")
    
    # Display metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            "Test R² Score", 
            f"{results['test_r2']:.3f}", 
            f"Train: {results['train_r2']:.3f}"
        )
    
    with col2:
        st.metric(
            "Test MAE", 
            f"{results['test_mae']:.2f}", 
            f"Train: {results['train_mae']:.2f}"
        )
    
    with col3:
        st.metric(
            "Test MSE", 
            f"{results['test_mse']:.2f}", 
            f"Train: {results['train_mse']:.2f}"
        )
    
    # Model performance visualizations
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Predictions", "📈 Residuals", "🎯 Feature Importance", "📋 Model Summary"])
    
    with tab1:
        render_predictions_tab(results)
    
    with tab2:
        render_residuals_tab(results)
    
    with tab3:
        render_feature_importance_tab(results)
    
    with tab4:
        render_model_summary_tab(results)

def render_predictions_tab(results):
    """Render predictions vs actual plot"""
    fig_pred = go.Figure()
    
    # Test set predictions
    fig_pred.add_trace(go.Scatter(
        x=results['y_test'],
        y=results['y_pred_test'],
        mode='markers',
        name='Test Set',
        marker=dict(color='#3b82f6', size=8, opacity=0.6)
    ))
    
    # Train set predictions
    fig_pred.add_trace(go.Scatter(
        x=results['y_train'],
        y=results['y_pred_train'],
        mode='markers',
        name='Train Set',
        marker=dict(color='#10b981', size=6, opacity=0.4)
    ))
    
    # Perfect prediction line
    all_y = np.concatenate([results['y_train'], results['y_test']])
    min_val = all_y.min()
    max_val = all_y.max()
    
    fig_pred.add_trace(go.Scatter(
        x=[min_val, max_val],
        y=[min_val, max_val],
        mode='lines',
        name='Perfect Prediction',
        line=dict(color='red', dash='dash')
    ))
    
    fig_pred.update_layout(
        title='Predictions vs Actual Values',
        xaxis_title='Actual',
        yaxis_title='Predicted',
        template='plotly_white',
        height=400
    )
    
    st.plotly_chart(fig_pred, use_container_width=True)

def render_residuals_tab(results):
    """Render residual analysis plots"""
    residuals_test = results['y_test'] - results['y_pred_test']
    residuals_train = results['y_train'] - results['y_pred_train']
    
    fig_residuals = make_subplots(
        rows=1, cols=2,
        subplot_titles=['Residual Distribution', 'Residuals vs Predicted']
    )
    
    # Histogram of residuals
    fig_residuals.add_trace(
        go.Histogram(x=residuals_test, name='Test', marker_color='#3b82f6', opacity=0.7),
        row=1, col=1
    )
    
    fig_residuals.add_trace(
        go.Histogram(x=residuals_train, name='Train', marker_color='#10b981', opacity=0.7),
        row=1, col=1
    )
    
    # Residuals vs Predicted
    fig_residuals.add_trace(
        go.Scatter(
            x=results['y_pred_test'], 
            y=residuals_test, 
            mode='markers',
            name='Test', 
            marker=dict(color='#3b82f6', size=6)
        ),
        row=1, col=2
    )
    
    fig_residuals.add_trace(
        go.Scatter(
            x=results['y_pred_train'], 
            y=residuals_train, 
            mode='markers',
            name='Train', 
            marker=dict(color='#10b981', size=4, opacity=0.5)
        ),
        row=1, col=2
    )
    
    # Add zero line
    fig_residuals.add_hline(y=0, line_dash="dash", line_color="red", row=1, col=2)
    
    fig_residuals.update_layout(
        template='plotly_white',
        height=400,
        showlegend=True
    )
    
    st.plotly_chart(fig_residuals, use_container_width=True)

def render_feature_importance_tab(results):
    """Render feature importance plot"""
    if hasattr(results['model'], 'feature_importances_'):
        importance_df = pd.DataFrame({
            'Feature': results['features'],
            'Importance': results['model'].feature_importances_
        }).sort_values('Importance', ascending=False)
        
        fig_importance = px.bar(
            importance_df,
            x='Importance',
            y='Feature',
            orientation='h',
            title='Feature Importance',
            color='Importance',
            color_continuous_scale='viridis'
        )
        
        fig_importance.update_layout(
            template='plotly_white',
            height=400
        )
        
        st.plotly_chart(fig_importance, use_container_width=True)
    else:
        st.info("Feature importance not available for this model type")

def render_model_summary_tab(results):
    """Render model summary information"""
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Model Information")
        st.write(f"**Model Type:** {results['model_type']}")
        st.write(f"**Target Variable:** {results['target']}")
        st.write(f"**Number of Features:** {len(results['features'])}")
        st.write(f"**Training Samples:** {len(results['y_train'])}")
        st.write(f"**Test Samples:** {len(results['y_test'])}")
    
    with col2:
        st.markdown("#### Performance Summary")
        performance_df = pd.DataFrame({
            'Metric': ['R² Score', 'MAE', 'MSE', 'RMSE'],
            'Train': [
                results['train_r2'],
                results['train_mae'],
                results['train_mse'],
                np.sqrt(results['train_mse'])
            ],
            'Test': [
                results['test_r2'],
                results['test_mae'],
                results['test_mse'],
                np.sqrt(results['test_mse'])
            ]
        })
        
        st.dataframe(performance_df, use_container_width=True)

def make_predictions_section():
    """Section for making new predictions"""
    st.markdown("Enter values for prediction:")
    
    model = get_from_session('trained_model')
    scaler = get_from_session('scaler')
    features = get_from_session('model_features')
    target = get_from_session('target_variable')
    
    # Input fields for features
    pred_inputs = {}
    cols = st.columns(min(3, len(features)))
    
    data = get_data()
    for i, feature in enumerate(features):
        col_idx = i % len(cols)
        with cols[col_idx]:
            pred_inputs[feature] = st.number_input(
                feature.replace('_', ' ').title(),
                value=float(data[feature].mean()),
                step=float(data[feature].std() / 10)
            )
    
    if st.button("Generate Forecast"):
        # Make prediction
        input_df = pd.DataFrame([pred_inputs])
        input_scaled = scaler.transform(input_df)
        prediction = model.predict(input_scaled)[0]
        
        # Calculate confidence interval (simplified)
        model_results = get_from_session('model_results')
        std_error = np.sqrt(model_results['test_mse'])
        lower_bound = prediction - 1.96 * std_error
        upper_bound = prediction + 1.96 * std_error
        
        # Display prediction
        st.markdown("### Prediction Result")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Predicted Value", f"{prediction:.2f}")
        
        with col2:
            st.metric("Lower Bound (95% CI)", f"{lower_bound:.2f}")
        
        with col3:
            st.metric("Upper Bound (95% CI)", f"{upper_bound:.2f}")
        
        # Visualization
        fig_forecast = go.Figure()
        
        fig_forecast.add_trace(go.Scatter(
            x=[target],
            y=[prediction],
            error_y=dict(
                type='data',
                symmetric=False,
                array=[upper_bound - prediction],
                arrayminus=[prediction - lower_bound]
            ),
            mode='markers',
            marker=dict(size=15, color='#3b82f6'),
            name='Prediction'
        ))
        
        fig_forecast.update_layout(
            title='Forecast with Confidence Interval',
            yaxis_title='Predicted Value',
            template='plotly_white',
            height=300,
            showlegend=False
        )
        
        st.plotly_chart(fig_forecast, use_container_width=True)