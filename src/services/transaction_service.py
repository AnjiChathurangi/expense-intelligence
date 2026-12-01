
import pandas as pd

from src.database.transaction_repository import (
    insert_transaction,
    update_anomaly_predictions,
    get_transaction_by_id
)

from src.models.prediction import predict_anomalies


def add_transaction(transaction):

    # Validate required fields
    required_fields = [
        "date",
        "category",
        "amount",
        "type"
    ]

    for field in required_fields:
        if field not in transaction or transaction[field] is None:
            raise ValueError(f"Missing required field: {field}")

    # Validate transaction type
    if transaction["type"] not in ["Expense", "Income"]:
        raise ValueError("Type must be Expense or Income.")

    # Validate amount
    amount = float(transaction["amount"])

    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")

    # Prepare transaction
    new_transaction = {
        "date": transaction["date"],
        "transaction_description": transaction.get(
            "transaction_description"
        ),
        "category": transaction["category"],
        "amount": amount,
        "type": transaction["type"]
    }

    # Generate predictions before saving
    input_df = pd.DataFrame([new_transaction])
    prediction_df = predict_anomalies(input_df)

    # Insert transaction into PostgreSQL
    transaction_id = insert_transaction(new_transaction)

    # Update the newly inserted transaction with predictions
    prediction_df["transaction_id"] = transaction_id

    update_anomaly_predictions(
        prediction_df[
            [
                "transaction_id",
                "anomaly_v1",
                "anomaly_v2",
                "anomaly_v3",
                "anomaly_status"
            ]
        ]
    )

    # Retrieve the saved transaction
    saved_transaction = get_transaction_by_id(transaction_id)

    return saved_transaction
