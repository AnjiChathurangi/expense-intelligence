
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import IsolationForest

from src.features.feature_engineering import create_date_features


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = PROJECT_ROOT / "models" / "saved_models"


def train_anomaly_models(clean_df):
    """
    Train three Isolation Forest models using expense transactions.
    Save trained models and their feature columns.
    """

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    # Select expense transactions
    expense_data = clean_df[
        clean_df["type"] == "Expense"
    ].copy()

    if expense_data.empty:
        raise ValueError("No expense transactions found.")

    # ==========================================
    # MODEL V1: Amount only
    # ==========================================

    X_v1 = expense_data[["amount"]]

    model_v1 = IsolationForest(
        contamination=0.02,
        random_state=42
    )

    model_v1.fit(X_v1)

    predictions_v1 = model_v1.predict(X_v1)

    # Save V1
    joblib.dump(
        model_v1,
        MODEL_DIR / "model_v1.joblib"
    )

    # ==========================================
    # MODEL V2: Amount + Category
    # ==========================================

    X_v2 = expense_data[["amount", "category"]].copy()

    X_v2 = pd.get_dummies(
        X_v2,
        columns=["category"],
        dtype=int
    )

    model_v2 = IsolationForest(
        contamination=0.02,
        random_state=42
    )

    model_v2.fit(X_v2)

    predictions_v2 = model_v2.predict(X_v2)

    # Save V2 and feature columns
    joblib.dump(
        model_v2,
        MODEL_DIR / "model_v2.joblib"
    )

    joblib.dump(
        X_v2.columns.tolist(),
        MODEL_DIR / "model_v2_features.joblib"
    )

    # ==========================================
    # MODEL V3: Amount + Date + Category
    # ==========================================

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
    ].copy()

    X_v3 = pd.get_dummies(
        X_v3,
        columns=["category"],
        dtype=int
    )

    model_v3 = IsolationForest(
        contamination=0.02,
        random_state=42
    )

    model_v3.fit(X_v3)

    predictions_v3 = model_v3.predict(X_v3)

    # Save V3 and feature columns
    joblib.dump(
        model_v3,
        MODEL_DIR / "model_v3.joblib"
    )

    joblib.dump(
        X_v3.columns.tolist(),
        MODEL_DIR / "model_v3_features.joblib"
    )

    # ==========================================
    # DISPLAY RESULTS
    # ==========================================

    print("Model V1 anomalies:", (predictions_v1 == -1).sum())
    print("Model V2 anomalies:", (predictions_v2 == -1).sum())
    print("Model V3 anomalies:", (predictions_v3 == -1).sum())

    print("\nAll models saved successfully.")
    print("Save location:", MODEL_DIR)

    return {
        "model_v1": model_v1,
        "model_v2": model_v2,
        "model_v3": model_v3
    }
