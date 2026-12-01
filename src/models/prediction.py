from pathlib import Path

import joblib
import pandas as pd

from src.features.feature_engineering import create_date_features

#model directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = PROJECT_ROOT / "models" / "saved_models"

def load_models():
    """
    Load trained Isolation Forest models
    and their corresponding feature columns.
    """

    model_v1 = joblib.load(MODEL_DIR / "model_v1.joblib")
    model_v2 = joblib.load(MODEL_DIR / "model_v2.joblib")
    model_v3 = joblib.load(MODEL_DIR / "model_v3.joblib")

    features_v2 = joblib.load(
        MODEL_DIR / "model_v2_features.joblib"
    )

    features_v3 = joblib.load(
        MODEL_DIR / "model_v3_features.joblib"
    )

    return {
        "model_v1": model_v1,
        "model_v2": model_v2,
        "model_v3": model_v3,
        "features_v2": features_v2,
        "features_v3": features_v3
    }


def predict_anomalies(df):
    """
    Generate anomaly predictions using V1, V2 and V3.

    Income transactions are excluded from evaluation.
    """

    df = df.copy()

    # Initialise prediction columns
    for column in ["anomaly_v1", "anomaly_v2", "anomaly_v3"]:
        df[column] = pd.Series(
            pd.NA,
            index=df.index,
            dtype="Int64"
        )

    df["anomaly_status"] = "Not evaluated"

    # Select expense transactions
    expense_data = df[df["type"] == "Expense"].copy()

    if expense_data.empty:
        return df

    # Load saved models
    models = load_models()

    
    # MODEL V1

    X_v1 = expense_data[["amount"]]

    predictions_v1 = models["model_v1"].predict(X_v1)

    # MODEL V2

    X_v2 = expense_data[["amount", "category"]]

    X_v2 = pd.get_dummies(
        X_v2,
        columns=["category"],
        dtype=int
    )

    X_v2 = X_v2.reindex(
        columns=models["features_v2"],
        fill_value=0
    )

    predictions_v2 = models["model_v2"].predict(X_v2)

    
    # MODEL V3

    expense_data_v3 = create_date_features(expense_data)

    X_v3 = expense_data_v3[
        [
            "amount",
            "month_sin",
            "month_cos",
            "day_sin",
            "day_cos",
            "category"
        ]
    ]

    X_v3 = pd.get_dummies(
        X_v3,
        columns=["category"],
        dtype=int
    )

    X_v3 = X_v3.reindex(
        columns=models["features_v3"],
        fill_value=0
    )

    predictions_v3 = models["model_v3"].predict(X_v3)

    # Store predictions
    df.loc[expense_data.index, "anomaly_v1"] = predictions_v1
    df.loc[expense_data.index, "anomaly_v2"] = predictions_v2
    df.loc[expense_data.index, "anomaly_v3"] = predictions_v3

    # V3 is the selected model
    df.loc[expense_data.index, "anomaly_status"] = "Normal"

    anomaly_indices = expense_data.index[predictions_v3 == -1]

    df.loc[anomaly_indices, "anomaly_status"] = "Anomaly"

    return df