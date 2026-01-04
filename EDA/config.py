"""
Configuration file for Power Grid Resilience Analysis project.
Contains file paths, analysis parameters, and output settings.
"""

import os

# Base directories
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), 'data')
OUTPUT_DIR = os.path.join(BASE_DIR, 'outputs')
FIGURE_DIR = os.path.join(OUTPUT_DIR, 'figures')
MODEL_DIR = os.path.join(OUTPUT_DIR, 'models')
REPORT_DIR = os.path.join(OUTPUT_DIR, 'reports')

# Input data paths
INCIDENTS_FILE = os.path.join(DATA_DIR, 'Customize_incidents_ALL EXCLUSIONS_MASTER.xlsx')
SUBSTATION_FILE = os.path.join(DATA_DIR, 'Substation.csv')
SUBSTATION_CUSTOM_FILE = os.path.join(DATA_DIR, 'Customize_Substation.csv')
LINES_FILE = os.path.join(DATA_DIR, 'Lines.csv')

# Output data paths
CLEANED_DATA = os.path.join(OUTPUT_DIR, 'data', 'cleaned_data.parquet')
TEMPORAL_RESULTS = os.path.join(OUTPUT_DIR, 'data', 'temporal_results.csv')
CAUSALITY_RESULTS = os.path.join(OUTPUT_DIR, 'data', 'causality_results.csv')
SPATIAL_RESULTS = os.path.join(OUTPUT_DIR, 'data', 'spatial_results.csv')
RELIABILITY_RESULTS = os.path.join(OUTPUT_DIR, 'data', 'reliability_indices.csv')
STATISTICAL_RESULTS = os.path.join(OUTPUT_DIR, 'data', 'statistical_validation.csv')

# Model output paths
RISK_SCORES = os.path.join(MODEL_DIR, 'risk_scores_all_substations.csv')
FEEDER_RISK_SCORES = os.path.join(MODEL_DIR, 'risk_scores_all_feeders.csv')
PREDICTIONS = os.path.join(MODEL_DIR, 'predictions_30_60_90_days.csv')

# Key column mappings (incidents)
INCIDENT_COLS = {
    'id': 'Job Display ID',
    'substation': 'Job Substation',
    'feeder': 'Job Feeder',
    'feeder_id': 'Feeder ID',
    'region': 'Job Region',
    'area': 'Job Area (DISTRICT)',
    'city': 'Job City',
    'off_time': 'Job OFF Time',
    'on_time': 'Job ON Time',
    'duration': 'Job Duration Mins',
    'customers': 'Custs Affected',
    'cmi': 'CMI',
    'cause_id': 'Cause ID',
    'cause_desc': 'Cause Desc',
    'equip_id': 'Equip ID',
    'equip_desc': 'Equip Desc',
    'device_type': 'Device Type',
    'saidi': 'Job SAIDI',
    'saifi': 'Job SAIFI',
    'caidi': 'Job CAIDI',
    'asai': 'Job ASAI',
    'oge_causes': 'OGE Causes',
    'major_storm': 'Major Storm Event  Y (Yes) or N (No)',
    'system_type': 'Distribution, Substation, Transmission',
    'transmission_voltage': 'Transmission Voltage (69kV, 138kV, 161kv) feeding distribution substation',
}

# Excel sheet configuration for incidents
INCIDENTS_SHEET = '2015-2021 Incidents wStorm&Caus'
INCIDENTS_HEADER_ROW = 1

# Key column mappings (substations)
SUBSTATION_COLS = {
    'x': 'X',
    'y': 'Y',
    'name': 'Name',
    'station_num': 'STATIONNUM',
    'voltage': 'Voltage',
    'plant_class': 'PLANTCLASS',
    'plant_status': 'PLANTSTATU',
    'install_date': 'INSTALLATI',
    'pmu': 'PMU',
    'maintained': 'MAINTAINED',
    'town': 'TOWN',
}

# Statistical parameters
CONFIDENCE_LEVEL = 0.95
ALPHA = 0.05
RANDOM_SEED = 42

# Time series parameters
ROLLING_WINDOWS = [7, 30, 90]  # Days
FORECAST_HORIZONS = [30, 60, 90]  # Days

# Pattern mining parameters
MIN_SUPPORT = 0.01
MIN_CONFIDENCE = 0.5
SEQUENTIAL_WINDOW_DAYS = 7

# Spatial analysis parameters
DBSCAN_EPS = 0.5
DBSCAN_MIN_SAMPLES = 5
KMEANS_N_CLUSTERS = 10

# Risk scoring weights
RISK_WEIGHTS = {
    'historical_frequency': 0.30,
    'avg_cmi': 0.25,
    'trend_direction': 0.15,
    'cause_severity': 0.15,
    'time_since_last': 0.10,
    'infrastructure_age': 0.05
}

# Reliability thresholds
RELIABILITY_TARGETS = {
    'saidi_annual': 120,  # minutes
    'saifi_annual': 1.2,  # interruptions
    'caidi_max': 120,  # minutes
    'asai_min': 0.9997,
}

# Visualization settings
FIGURE_DPI = 300
FIGURE_FORMAT = ['png', 'pdf']
INTERACTIVE_FORMAT = 'html'
DEFAULT_FIGSIZE = (12, 8)
COLOR_PALETTE = 'viridis'
MAP_TILE_LAYER = 'OpenStreetMap'

PLOT_SETTINGS = {
    'font_size': 12,
    'title_size': 14,
    'label_size': 12,
    'legend_size': 10,
    'style': 'whitegrid'
}
