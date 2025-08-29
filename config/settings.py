"""
Configuration settings for Air Quality Epidemiological Analysis
"""

import os
from pathlib import Path

# Project root directory
PROJECT_ROOT = Path(__file__).parent.parent

# Data directories
DATA_DIR = PROJECT_ROOT / 'data'
RAW_DATA_DIR = DATA_DIR / 'raw'
PROCESSED_DATA_DIR = DATA_DIR / 'processed'
EXTERNAL_DATA_DIR = DATA_DIR / 'external'

# Results directories
RESULTS_DIR = PROJECT_ROOT / 'results'
FIGURES_DIR = RESULTS_DIR / 'figures'
REPORTS_DIR = RESULTS_DIR / 'reports'
MODELS_DIR = RESULTS_DIR / 'models'
TABLES_DIR = RESULTS_DIR / 'tables'

# Create directories if they don't exist
for dir_path in [DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR, EXTERNAL_DATA_DIR,
                  RESULTS_DIR, FIGURES_DIR, REPORTS_DIR, MODELS_DIR, TABLES_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

# Data file names
PM25_FILE = 'exposure data  PM2.5.csv'
PNEUMONIA_FILE = 'outcome data  pneumonia.csv'
TB_FILE = 'outcome data  TB.csv'

# Analysis parameters
DEFAULT_PARAMS = {
    'timeframe_years': 5,
    'confidence_level': 0.95,
    'hotspot_percentile': 75,
    'window_size': 12,  # for time series
    'cv_splits': 3,  # cross-validation splits
}

# Intervention scenarios configuration
INTERVENTION_SCENARIOS = {
    'baseline': {
        'name': 'Baseline (No Intervention)',
        'pm25_reduction': 0.0,
        'implementation_time': 0,
        'cost_factor': 1.0,
        'sustainability_score': 0.5
    },
    'traffic_control': {
        'name': 'Traffic Carbon Emission Controls',
        'pm25_reduction': 0.25,
        'implementation_time': 12,
        'cost_factor': 2.5,
        'sustainability_score': 0.7
    },
    'green_spaces': {
        'name': 'Urban Green Space Expansion',
        'pm25_reduction': 0.15,
        'implementation_time': 24,
        'cost_factor': 3.0,
        'sustainability_score': 0.9
    },
    'road_paving': {
        'name': 'Road Paving (Dust Reduction)',
        'pm25_reduction': 0.20,
        'implementation_time': 18,
        'cost_factor': 4.0,
        'sustainability_score': 0.8
    },
    'combined_traffic_green': {
        'name': 'Combined: Traffic Control + Green Spaces',
        'pm25_reduction': 0.35,
        'implementation_time': 24,
        'cost_factor': 5.0,
        'sustainability_score': 0.85
    },
    'all_interventions': {
        'name': 'All Interventions Combined',
        'pm25_reduction': 0.45,
        'implementation_time': 36,
        'cost_factor': 8.0,
        'sustainability_score': 0.9
    }
}

# Concentration-response functions (per 10 μg/m³ PM2.5 increase)
CONCENTRATION_RESPONSE = {
    'pneumonia': 1.12,  # 12% increase
    'tb': 1.08,  # 8% increase
    'ili': 1.15,  # 15% increase
    'sari': 1.20  # 20% increase
}

# County mapping patterns
COUNTY_PATTERNS = {
    'Kampala': ['Kampala', 'kampala', 'Central'],
    'Nakawa': ['Nakawa', 'nakawa'],
    'Makindye': ['Makindye', 'makindye'],
    'Kawempe': ['Kawempe', 'kawempe'],
    'Rubaga': ['Rubaga', 'rubaga'],
    'Wakiso': ['Wakiso', 'wakiso', 'Nansana'],
    'Kira': ['Kira', 'kira', 'Municipality']
}

# Visualization settings
VIZ_CONFIG = {
    'figure_size': (12, 8),
    'dpi': 300,
    'style': 'seaborn-v0_8-darkgrid',
    'color_palette': 'husl',
    'font_size': 12
}

# Model configurations
MODEL_CONFIG = {
    'random_state': 42,
    'test_size': 0.2,
    'n_estimators': 100,
    'max_depth': None,
    'min_samples_split': 2,
    'min_samples_leaf': 1
}

# Logging configuration
LOGGING_CONFIG = {
    'level': 'INFO',
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'date_format': '%Y-%m-%d %H:%M:%S'
}

# Report templates
REPORT_TEMPLATES = {
    'executive_summary': {
        'max_length': 2000,
        'include_recommendations': True,
        'include_visualizations': False
    },
    'technical_report': {
        'max_length': 10000,
        'include_methodology': True,
        'include_visualizations': True,
        'include_appendix': True
    }
}

# Export configurations
EXPORT_CONFIG = {
    'csv_encoding': 'utf-8',
    'csv_separator': ',',
    'float_format': '%.2f',
    'date_format': '%Y-%m-%d'
}