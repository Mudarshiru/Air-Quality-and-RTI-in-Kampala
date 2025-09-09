This is my first edit on GitHub!

# Kampala Air Quality and Tuberculosis Analysis

## 📋 Project Overview

This repository contains a comprehensive time series analysis examining the relationship between air quality (PM2.5 concentrations) and tuberculosis (TB) incidence in Kampala, Uganda. The study employs advanced statistical methods, machine learning models, and intervention simulation to provide evidence-based recommendations for public health policy.

### 🎯 Research Objectives

1. **Quantify the relationship** between PM2.5 air pollution and TB cases in Kampala
2. **Analyze temporal patterns** and seasonal variations in both variables
3. **Develop predictive models** for TB case forecasting
4. **Simulate intervention scenarios** to assess cost-effectiveness of air quality improvements
5. **Provide policy recommendations** based on statistical evidence

## 📊 Dataset Description

### Data Sources
- **Study Period**: January 2021 - October 2024 (182 weekly observations)
- **Geographic Coverage**: Kampala, Uganda
- **Data Frequency**: Weekly aggregated data

### Variables
- **PM2.5**: Particulate matter concentration (μg/m³)
- **TB Cases**: Weekly tuberculosis case counts
- **Weather Variables**: Temperature (°C) and humidity (%)
- **Temporal Features**: Date, year, month, week, season, quarter

### Data Quality
- **Missing Data**: 15 weeks of missing observations handled through interpolation
- **WHO Guidelines**: Average PM2.5 (27.68 μg/m³) exceeds WHO guideline (25 μg/m³) by 2.7 μg/m³
- **Total TB Cases**: 9,658 cases recorded over study period

## 🛠️ Project Structure

```
TimeSeriesAnalysis/
├── README.md                    # This file
├── requirements.txt             # Python dependencies
├── app.py                      # Main Streamlit application
├── streamlit_app.py            # Multi-page Streamlit interface
├── timeseries_health_analysis.py # Core analysis module
├── 
├── config/                     # Configuration files
│   ├── __init__.py
│   └── settings.py
├── 
├── data/                       # Data files
│   ├── clean_data.csv         # Processed dataset
│   ├── final_data.csv         # Final merged dataset
│   └── external/              # External data sources
├── 
├── src/                        # Source modules
│   ├── data_processor.py      # Data loading and preprocessing
│   ├── time_series_modeler.py # Time series modeling
│   ├── intervention_simulator.py # Intervention analysis
│   ├── spatial_analyzer.py    # Spatial analysis tools
│   ├── visualizer.py          # Visualization functions
│   └── report_generator.py    # Report generation
├── 
├── notebooks/                  # Analysis notebooks
│   ├── simulation.ipynb       # Main analysis pipeline
│   ├── simulation2.ipynb      # Extended analysis
│   └── Analysis 2.py          # Python analysis script
├── 
├── pages/                      # Streamlit pages
│   ├── dashboard.py           # Main dashboard
│   ├── data_explorer.py       # Data exploration
│   ├── intervention_simulator.py # Intervention simulation
│   ├── predictive_modeling.py # ML models
│   ├── spatial_analysis.py    # Spatial analysis
│   ├── sensitivity_analysis.py # Sensitivity analysis
│   └── reports.py             # Report generation
├── 
├── results/                    # Analysis outputs
│   ├── model_performance.csv  # ML model results
│   ├── intervention_scenarios.csv # Intervention analysis
│   ├── feature_importance.csv # Feature importance
│   ├── figures/               # Generated plots
│   └── reports/               # Generated reports
├── 
├── utils/                      # Utility functions
│   ├── helpers.py             # Helper functions
│   ├── styling.py             # UI styling
│   └── session_state.py       # State management
└── 
└── presentations/              # Study presentations
    ├── Presentation.html      # Main presentation
    └── slides.html            # Additional slides
```

## 🔬 Analytical Methods

### 1. Exploratory Data Analysis
- **Correlation Analysis**: PM2.5-TB correlation: -0.072 (weak negative)
- **Temporal Trends**: Identification of seasonal patterns and long-term trends
- **Data Quality Assessment**: Missing data patterns and outlier detection

### 2. Time Series Analysis

#### Interrupted Time Series Analysis (ITSA)
- **Intervention Date**: January 1, 2022 (midpoint analysis)
- **Model Results**:
  - Baseline Level: 12.53 cases (p=0.0587)
  - Trend Change: 0.569 cases/month (p=0.0037)
- **Purpose**: Assess impact of hypothetical interventions on TB trends

#### Seasonal Decomposition
- **Method**: Additive decomposition with 12-month period
- **Findings**: Strong seasonal correlation (-0.863) between PM2.5 and TB patterns
- **Peak Season**: Identified months with highest TB incidence

### 3. Machine Learning Models

#### Model Performance
| Model | R² Score | MAE | RMSE |
|-------|----------|-----|------|
| Random Forest | 0.713 | 6.56 | 14.05 |
| Gradient Boosting | -0.223 | 13.84 | 17.68 |

#### Feature Engineering
- **Lag Features**: 32 lag variables (1-4 week lags)
- **Moving Averages**: 12 moving average features (7, 14, 30-day windows)
- **Calendar Features**: 10 temporal features (month, quarter, seasonality)
- **Change Features**: 6 differential and percentage change features

#### Feature Importance (Top 10)
1. **tb_lag_1** (39.1%) - Previous week TB cases
2. **tb_lag_3** (11.5%) - 3-week lagged TB cases
3. **tb_lag_2** (8.9%) - 2-week lagged TB cases
4. **pm25_lag_3** (7.3%) - 3-week lagged PM2.5
5. **week_of_year** (5.8%) - Seasonal timing
6. **avghumidity** (5.2%) - Average humidity
7. **pm2_5** (4.9%) - Current PM2.5 levels
8. **pm25_ma_7** (3.6%) - 7-day PM2.5 moving average

### 4. Forecasting Models

#### SARIMA Model
- **Configuration**: ARIMA(1,1,1) × (1,1,1)₁₂
- **Performance**:
  - MAE: 12.00 cases
  - RMSE: 15.91 cases
  - AIC: 1444.18, BIC: 1459.49
- **Stationarity**: TB series is non-stationary (p=0.2710)

#### Prophet Forecasting
- **Features**: Seasonal decomposition with yearly patterns
- **Forecast Horizon**: 5 years (60 months)
- **Components**: Trend, yearly seasonality, residuals

### 5. Intervention Simulation

#### Concentration-Response Function
- **Beta Coefficient**: 0.08 (8% increase in TB risk per 10 μg/m³ PM2.5)
- **Population**: 1.5 million (Kampala metropolitan area)
- **Time Horizon**: 5 years for health impact assessment

#### Intervention Scenarios

| Scenario | PM2.5 Reduction | Final PM2.5 | TB Cases Prevented | Cost Factor | Cost per Case |
|----------|-----------------|-------------|-------------------|-------------|---------------|
| **Traffic Control** | 25% | 20.8 μg/m³ | 501 cases | 2.5× | $4,992 |
| **Green Spaces** | 15% | 23.5 μg/m³ | 304 cases | 3.0× | $9,878 |
| **Dust Control** | 20% | 22.1 μg/m³ | 403 cases | 4.0× | $9,931 |
| **Combined** | 35% | 18.0 μg/m³ | 694 cases | 5.0× | $7,206 |

#### Cost-Effectiveness Analysis
- **Most Effective**: Combined approach (35% reduction, 694 cases prevented)
- **Most Cost-Effective**: Traffic control ($4,992 per case prevented)
- **Economic Model**: Includes implementation costs, healthcare savings, and BCR calculations

### 6. Monte Carlo Uncertainty Analysis
- **Simulations**: 1,000 iterations with parameter uncertainty
- **Variables**: Beta coefficient uncertainty (±0.02), implementation effectiveness (±20%)
- **Output**: 95% confidence intervals for all intervention metrics

## 📈 Key Findings

### Environmental Health Relationship
1. **Weak Direct Correlation** (-0.072) between PM2.5 and TB cases
2. **Strong Seasonal Correlation** (-0.863) in decomposed patterns
3. **Lag Effects**: 3-week lagged PM2.5 shows strongest predictive power
4. **Weather Influence**: Humidity (5.2% importance) affects both variables

### Predictive Modeling
1. **Random Forest** performs best (R² = 0.713)
2. **Lag Features** dominate model importance (59.5% combined)
3. **Environmental Variables** contribute 17% to predictions
4. **Seasonal Patterns** explain 30% of TB case variance

### Intervention Effectiveness
1. **Traffic Control** offers best cost-effectiveness ratio
2. **Combined Interventions** prevent most cases (694 over 5 years)
3. **PM2.5 Reduction** of 25% achieves WHO guideline compliance
4. **Cost Range**: $4,992 - $9,931 per TB case prevented

### Policy Implications
1. **Recommended Strategy**: Traffic control measures as primary intervention
2. **Health Co-benefits**: Respiratory disease reduction beyond TB
3. **Economic Viability**: Positive cost-benefit potential with healthcare savings
4. **Implementation Timeline**: 2-5 year phased approach recommended

## 🚀 How to Run the Analysis

### Prerequisites
```bash
pip install -r requirements.txt
```

### Main Applications

#### 1. Streamlit Dashboard
```bash
streamlit run streamlit_app.py
```
- Interactive multi-page dashboard
- Real-time analysis and visualization
- Intervention scenario simulator
- Report generation tools

#### 2. Core Analysis Module
```python
from timeseries_health_analysis import TimeSeriesHealthAnalyzer, InterventionSimulator

# Load and analyze data
analyzer = TimeSeriesHealthAnalyzer(data, date_col='ds', pm_col='pm2_5', health_col='TB')
itsa_results = analyzer.run_itsa('2022-01-01')
ml_results = analyzer.build_ml_model()

# Run intervention simulations
simulator = InterventionSimulator(baseline_pm25=27.7, baseline_tb=53.1)
results = simulator.simulate_scenario(pm25_reduction_pct=25)
```

#### 3. Jupyter Notebooks
- `notebooks/simulation.ipynb` - Main analysis pipeline
- `notebooks/simulation2.ipynb` - Extended analysis with additional models
- `notebooks/Analysis 2.py` - Python script version

### Data Processing Pipeline
1. **Data Loading**: `src/data_processor.py`
2. **Feature Engineering**: Lag features, moving averages, seasonal encoding
3. **Model Training**: Multiple algorithms with cross-validation
4. **Intervention Simulation**: Cost-effectiveness analysis
5. **Visualization**: Interactive plots and dashboards

## 📋 Dependencies

### Core Libraries
- **pandas** (2.0+): Data manipulation and analysis
- **numpy**: Numerical computations
- **scikit-learn**: Machine learning models
- **statsmodels**: Time series analysis and ITSA
- **prophet**: Forecasting models

### Visualization
- **plotly**: Interactive visualizations
- **matplotlib**: Static plots
- **seaborn**: Statistical plotting
- **streamlit**: Web applications

### Analysis Tools
- **pycaret**: Automated machine learning
- **scipy**: Statistical functions
- **catboost**: Gradient boosting models

## 📊 Results Summary

### Study Impact
- **Evidence Base**: Quantified air quality-health relationships in East African context
- **Policy Relevance**: Cost-effective intervention strategies for urban health
- **Methodology**: Reproducible framework for similar epidemiological studies
- **Public Health**: 500-700 TB cases preventable through air quality improvements

### Technical Contributions
- **Feature Engineering**: Comprehensive lag and seasonal feature set
- **Model Validation**: Time series cross-validation for robust estimates
- **Uncertainty Quantification**: Monte Carlo simulation for confidence intervals
- **Economic Analysis**: Integrated health economics with environmental benefits

### Limitations
1. **Ecological Fallacy**: Population-level analysis may not reflect individual exposure
2. **Confounding Variables**: Other air pollutants and socioeconomic factors not included
3. **Data Quality**: Missing observations and measurement uncertainty
4. **Causality**: Observational study design limits causal inference

## 🔬 Future Research Directions

### Methodological Enhancements
1. **Individual-Level Data**: Personal exposure monitoring and health records
2. **Multi-Pollutant Models**: Include NO₂, SO₂, and other urban air pollutants
3. **Spatial Analysis**: High-resolution exposure mapping and hotspot identification
4. **Causal Inference**: Natural experiments and instrumental variable approaches

### Policy Extensions
1. **Health Economics**: Full economic evaluation including healthcare costs
2. **Co-benefits Analysis**: Air quality improvements across multiple health outcomes
3. **Implementation Research**: Real-world effectiveness of intervention strategies
4. **Regional Scaling**: Extension to other East African urban centers

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Run tests: `python -m pytest tests/`
4. Submit pull requests with documentation

### Data Contributions
- Additional time series data from other Uganda districts
- Improved air quality monitoring data
- Socioeconomic and demographic variables
- Validation datasets from similar settings

## 📚 References and Citations

### Key Literature
1. WHO Air Quality Guidelines (2021)
2. Concentration-response functions for TB-air pollution relationships
3. Time series analysis methods in environmental epidemiology
4. Health economic evaluation frameworks

### Data Sources
- Uganda Ministry of Health TB surveillance data
- Air quality monitoring network (Kampala)
- Uganda Bureau of Statistics demographic data
- World Health Organization environmental health indicators

## 📧 Contact Information

For questions, collaborations, or data requests, please contact the research team through the GitHub repository issues or discussions.

---

*This analysis was conducted as part of ongoing research into environmental health relationships in East African urban settings. All code and methods are made available for reproducibility and research transparency.*

## 🏷️ License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

**Last Updated**: August 2024  
**Analysis Period**: January 2021 - October 2024  
**Study Location**: Kampala, Uganda
