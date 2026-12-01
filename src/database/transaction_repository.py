import pandas as pd
from sqlalchemy import text
from src.db_connection import engine

#retrieve all transactions
def get_all_transactions():
    """
    Retrieve all transactions from PostgreSQL.
    """
    query = text("""
    SELECT *
    FROM transactions
    ORDER BY transaction_id """)

    with engine.connect() as connection:
        df = pd.read_sql_query(query, connection)

    return df

#retrieve a transaction by id
def get_transaction_by_id(transaction_id):
    """
    Retrieve one transaction using its transaction ID.
    """

    query = text("""
        SELECT *
        FROM transactions
        WHERE transaction_id = :transaction_id
    """)

    with engine.connect() as connection:
        df = pd.read_sql_query(
            query,
            connection,
            params={"transaction_id": transaction_id}
        )

    if df.empty:
        return None

    return df.iloc[0].to_dict()

# insert a new transaction
def insert_transaction(transaction):
    """
    Insert a new transaction into PostgreSQL.
    """

    required_fields = ["date", "amount", "type"]

    for field in required_fields:
        if field not in transaction or transaction[field] is None:
            raise ValueError(f"Missing required field: {field}")

    query = text("""
        INSERT INTO transactions (
            date,
            transaction_description,
            category,
            amount,
            type
        )
        VALUES (
            :date,
            :transaction_description,
            :category,
            :amount,
            :type
        )
        RETURNING transaction_id
    """)

    params = {
        "date": transaction["date"],
        "transaction_description": transaction.get(
            "transaction_description"
        ),
        "category": transaction.get("category"),
        "amount": transaction["amount"],
        "type": transaction["type"]
    }

    with engine.begin() as connection:
        result = connection.execute(query, params)
        transaction_id = result.scalar_one()

    return transaction_id


#update anomaly prediction
def update_anomaly_predictions(predictions_df):
    """
    Update anomaly predictions for existing transactions.

    Requires:
    transaction_id, anomaly_v1, anomaly_v2,
    anomaly_v3 and anomaly_status.
    """

    required_columns = [
        "transaction_id",
        "anomaly_v1",
        "anomaly_v2",
        "anomaly_v3",
        "anomaly_status"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in predictions_df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    if predictions_df["transaction_id"].isna().any():
        raise ValueError("Transaction IDs cannot be missing.")

    if predictions_df["transaction_id"].duplicated().any():
        raise ValueError("Duplicate transaction IDs found.")

    query = text("""
        UPDATE transactions
        SET
            anomaly_v1 = :anomaly_v1,
            anomaly_v2 = :anomaly_v2,
            anomaly_v3 = :anomaly_v3,
            anomaly_status = :anomaly_status
        WHERE transaction_id = :transaction_id
    """)

    records = []

    for record in predictions_df[required_columns].to_dict(
        orient="records"
    ):
        # Convert pandas missing values to Python None
        for key, value in record.items():
            if pd.isna(value):
                record[key] = None

        records.append(record)

    if not records:
        return 0

    with engine.begin() as connection:
        result = connection.execute(query, records)

    return result.rowcount



