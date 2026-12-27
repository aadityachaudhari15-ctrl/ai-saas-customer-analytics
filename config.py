from pathlib import Path

# Project Directory
BASE_DIR = Path(__file__).resolve().parent

# Dataset Path
DATA_PATH = BASE_DIR / "data" / "cleaned" / "telco_churn_segmented.csv"

# Model Paths
MODELS_DIR = BASE_DIR / "models"

MODEL_PATH = MODELS_DIR / "churn_model.joblib"
SCALER_PATH = MODELS_DIR / "scaler.joblib"
FEATURES_PATH = MODELS_DIR / "feature_columns.json"
METRICS_PATH = MODELS_DIR / "metrics.json"

# Application Settings
APP_TITLE = "AI SaaS Customer Analytics"

# Dashboard Theme
COLORS = {
    "primary": "#3B82F6",
    "accent": "#60A5FA",
    "background": "#0B1B3A",
    "card": "#12264F",
    "text": "#E6EDF7",
    "churn": "#F87171",
    "retained": "#34D399",
}

# Customer Risk Segments
RISK_ORDER = [
    "Low Risk",
    "Medium Risk",
    "High Risk",
]

RISK_COLORS = {
    "Low Risk": "#34D399",
    "Medium Risk": "#FBBF24",
    "High Risk": "#F87171",
}