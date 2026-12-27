import json
import joblib
import pandas as pd
import streamlit as st
import config


@st.cache_data
def load_data():
    """Load and prepare the customer churn dataset."""

    if not config.DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {config.DATA_PATH}"
        )

    df = pd.read_csv(config.DATA_PATH)

    numeric_columns = [
        "TotalCharges",
        "MonthlyCharges",
        "tenure",
    ]

    for column in numeric_columns:
        if column in df.columns:
            df[column] = pd.to_numeric(
                df[column], errors="coerce"
            )

    return df


@st.cache_resource
def load_model_artifacts():
    """Load trained model, scaler, features and metrics."""

    required_files = [
        config.MODEL_PATH,
        config.SCALER_PATH,
        config.FEATURES_PATH,
        config.METRICS_PATH,
    ]

    for file_path in required_files:
        if not file_path.exists():
            raise FileNotFoundError(
                f"Required model file not found: {file_path}"
            )

    model = joblib.load(config.MODEL_PATH)
    scaler = joblib.load(config.SCALER_PATH)

    with open(config.FEATURES_PATH, "r", encoding="utf-8") as file:
        feature_columns = json.load(file)

    with open(config.METRICS_PATH, "r", encoding="utf-8") as file:
        metrics = json.load(file)

    return model, scaler, feature_columns, metrics


def prepare_input_features(user_input, feature_columns):
    """Convert customer input into model training feature format."""

    raw_df = pd.DataFrame([user_input])

    encoded_df = pd.get_dummies(raw_df)

    aligned_df = encoded_df.reindex(
        columns=feature_columns,
        fill_value=0
    )

    return aligned_df


def predict_churn(user_input):
    """Predict customer churn and return label with probability."""

    model, scaler, feature_columns, _ = load_model_artifacts()

    aligned_df = prepare_input_features(
        user_input,
        feature_columns
    )

    scaled_features = scaler.transform(aligned_df)

    prediction = model.predict(scaled_features)[0]

    classes = list(model.classes_)

    positive_class_index = next(
        (
            index for index, label in enumerate(classes)
            if str(label).strip().lower() in ["1", "yes", "true"]
        ),
        None
    )

    if positive_class_index is None:
        raise ValueError(
            "Could not identify the positive churn class in model.classes_."
        )

    churn_prob = float(
        model.predict_proba(scaled_features)[0][positive_class_index]
    )

    label = (
        "Yes"
        if str(prediction).strip().lower() in ["1", "yes", "true"]
        else "No"
    )

    return label, churn_prob
