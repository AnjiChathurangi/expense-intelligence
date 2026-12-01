
import pandas as pd


def get_financial_summary(df):
    """Calculate overall income, expenses, and net balance."""

    total_income = df.loc[
        df["type"] == "Income", "amount"
    ].sum()

    total_expenses = df.loc[
        df["type"] == "Expense", "amount"
    ].sum()

    net_balance = total_income - total_expenses

    return {
        "total_income": round(float(total_income), 2),
        "total_expenses": round(float(total_expenses), 2),
        "net_balance": round(float(net_balance), 2),
        "total_transactions": int(len(df)),
        "expense_transactions": int(
            (df["type"] == "Expense").sum()
        ),
        "income_transactions": int(
            (df["type"] == "Income").sum()
        )
    }


def get_category_summary(df):
    """Calculate spending totals for each expense category."""

    expenses = df[
        df["type"] == "Expense"
    ].copy()

    if expenses.empty:
        return pd.DataFrame(
            columns=[
                "category",
                "total_spending",
                "transaction_count",
                "average_spending",
                "percentage"
            ]
        )

    category_summary = (
        expenses.groupby("category")
        .agg(
            total_spending=("amount", "sum"),
            transaction_count=("amount", "count"),
            average_spending=("amount", "mean")
        )
        .reset_index()
    )

    total_spending = category_summary[
        "total_spending"
    ].sum()

    if total_spending > 0:
        category_summary["percentage"] = (
            category_summary["total_spending"]
            / total_spending
            * 100
        )
    else:
        category_summary["percentage"] = 0.0

    category_summary = category_summary.sort_values(
        by="total_spending",
        ascending=False
    ).reset_index(drop=True)

    category_summary["total_spending"] = (
        category_summary["total_spending"].round(2)
    )

    category_summary["average_spending"] = (
        category_summary["average_spending"].round(2)
    )

    category_summary["percentage"] = (
        category_summary["percentage"].round(2)
    )

    category_summary["transaction_count"] = (
        category_summary["transaction_count"].astype(int)
    )

    return category_summary


def get_monthly_summary(df):
    """Calculate monthly income, expenses, and net balance."""

    if df.empty:
        return pd.DataFrame(
            columns=[
                "year_month",
                "Income",
                "Expense",
                "Net_Balance"
            ]
        )

    df = df.copy()

    df["date"] = pd.to_datetime(df["date"])

    df["year_month"] = df["date"].dt.to_period("M")

    monthly_summary = (
        df.groupby(["year_month", "type"])["amount"]
        .sum()
        .unstack(fill_value=0)
    )

    # Ensure both columns exist
    for column in ["Income", "Expense"]:
        if column not in monthly_summary.columns:
            monthly_summary[column] = 0

    monthly_summary = monthly_summary[
        ["Income", "Expense"]
    ]

    monthly_summary["Net_Balance"] = (
        monthly_summary["Income"]
        - monthly_summary["Expense"]
    )

    monthly_summary = monthly_summary.reset_index()

    monthly_summary["year_month"] = (
        monthly_summary["year_month"].astype(str)
    )

    monthly_summary = monthly_summary.sort_values(
        "year_month"
    ).reset_index(drop=True)

    monetary_columns = [
        "Income",
        "Expense",
        "Net_Balance"
    ]

    monthly_summary[monetary_columns] = (
        monthly_summary[monetary_columns].round(2)
    )

    return monthly_summary


def get_anomaly_summary(df):
    """Summarize anomaly detection results."""

    expenses = df[
        df["type"] == "Expense"
    ].copy()

    total_expenses = len(expenses)

    anomaly_transactions = expenses[
        expenses["anomaly_status"] == "Anomaly"
    ].copy()

    anomaly_count = len(anomaly_transactions)

    normal_count = (
        expenses["anomaly_status"] == "Normal"
    ).sum()

    anomaly_percentage = (
        anomaly_count / total_expenses * 100
        if total_expenses > 0
        else 0.0
    )

    anomaly_transactions = anomaly_transactions.sort_values(
        by="amount",
        ascending=False
    )

    return {
        "total_expenses": int(total_expenses),
        "anomaly_count": int(anomaly_count),
        "normal_count": int(normal_count),
        "anomaly_percentage": round(
            float(anomaly_percentage), 2
        ),
        "anomaly_transactions": anomaly_transactions
    }


def get_transaction_statistics(df):
    """Calculate descriptive transaction statistics."""

    expenses = df.loc[
        df["type"] == "Expense", "amount"
    ]

    income = df.loc[
        df["type"] == "Income", "amount"
    ]

    def calculate_statistics(series):
        if series.empty:
            return {
                "average": 0.0,
                "median": 0.0,
                "maximum": 0.0,
                "minimum": 0.0
            }

        return {
            "average": round(float(series.mean()), 2),
            "median": round(float(series.median()), 2),
            "maximum": round(float(series.max()), 2),
            "minimum": round(float(series.min()), 2)
        }

    expense_stats = calculate_statistics(expenses)
    income_stats = calculate_statistics(income)

    return {
        "average_expense": expense_stats["average"],
        "median_expense": expense_stats["median"],
        "maximum_expense": expense_stats["maximum"],
        "minimum_expense": expense_stats["minimum"],
        "average_income": income_stats["average"],
        "maximum_income": income_stats["maximum"],
        "minimum_income": income_stats["minimum"]
    }
