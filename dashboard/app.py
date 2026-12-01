import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st
import pandas as pd
import plotly.express as px

from src.database.transaction_repository import get_all_transactions
from src.analysis.spending_analysis import (
    get_financial_summary,
    get_category_summary,
    get_monthly_summary,
    get_anomaly_summary,
    get_transaction_statistics
)
from src.services.transaction_service import add_transaction

#page configuration

st.set_page_config(
    page_title="Expense Intelligence System",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

#custom dashboard styling

st.markdown("""

<style>

    /* Main application background */
    .stApp {
        background-color: #f5f7fb;
        color: #1e293b;
    }

    /* Main content spacing */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1450px;
    }

    /* General text colour */
    .stApp p,
    .stApp li,
    .stApp label,
    .stApp div[data-testid="stMarkdownContainer"] {
        color: #334155;
    }

    /* Headings */
    h1 {
        color: #172554 !important;
        font-weight: 700;
    }

    h2, h3, h4 {
        color: #1e293b !important;
        font-weight: 600;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #172554;
    }

    section[data-testid="stSidebar"] * {
        color: #ffffff !important;
    }

    /* KPI cards */
    div[data-testid="stMetric"] {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }

    div[data-testid="stMetricLabel"] {
        color: #64748b !important;
        font-weight: 500;
    }

    div[data-testid="stMetricValue"] {
        color: #172554 !important;
        font-weight: 700;
    }

    /* Dataframes */
    div[data-testid="stDataFrame"] {
        border: 1px solid #e2e8f0;
        border-radius: 10px;
    }

    /* Sidebar collapse button */
    section[data-testid="stSidebar"] button {
        color: #ffffff !important;
    }

    /* Save Transaction button */
    div[data-testid="stFormSubmitButton"] button {
        background-color: #172554 !important;
        color: #ffffff !important;
        border: 1px solid #172554 !important;
    }

    div[data-testid="stFormSubmitButton"] button p {
        color: #ffffff !important;
    }

    div[data-testid="stFormSubmitButton"] button:hover {
        background-color: #1e40af !important;
        color: #ffffff !important;
    }

    /* Restore Streamlit's native top toolbar */
    header[data-testid="stHeader"],
    header[data-testid="stHeader"] * {
        color: revert !important;
    }

</style>
""", unsafe_allow_html=True)


# Load transaction data

@st.cache_data(ttl=60)
def load_transactions():
    return get_all_transactions()

try:
    transactions = load_transactions()

except Exception as e:
    st.error(f"Unable to load transaction data: {e}")
    st.stop()


if transactions.empty:
    st.warning("No transactions are available.")
    st.stop()

# Convert transaction dates to pandas datetime format
transactions["date"] = pd.to_datetime(transactions["date"])


# Sidebar

st.sidebar.title("Expense Inteliigence")

st.sidebar.markdown(
    "Personal Financial Analytics"
)

st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard Overview",
        "Spending Analysis",
        "Anomaly Monitoring",
        "Transaction Explorer",
        "Add Transaction"
    ]
)

st.sidebar.divider()

st.sidebar.caption(
    "Powered by Python, PostgreSQL, "
    "Streamlit and Isolation Forest"
)


# CALCULATE ANALYTICS

financial_summary = get_financial_summary(transactions)

category_summary = get_category_summary(transactions)

monthly_summary = get_monthly_summary(transactions)

anomaly_summary = get_anomaly_summary(transactions)

transaction_statistics = get_transaction_statistics(
    transactions
)


# Dashboard Overview

if page == "Dashboard Overview":

    st.title("Financial Overview")

    st.markdown(
        "Monitor your financial performance, "
        "explore spending patterns and track unusual transactions."
    )

    st.divider()

    # --------------------------------------------------
    # DATE FILTER
    # --------------------------------------------------

    st.subheader("Dashboard Filters")

    transactions["date"] = pd.to_datetime(
        transactions["date"]
    )

    min_date = transactions["date"].min().date()
    max_date = transactions["date"].max().date()

    selected_dates = st.date_input(
        "Select Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    if len(selected_dates) == 2:

        start_date, end_date = selected_dates

        overview_data = transactions[
            transactions["date"].between(
                pd.Timestamp(start_date),
                pd.Timestamp(end_date) + pd.Timedelta(days=1)
                - pd.Timedelta(microseconds=1)
            )
        ].copy()

    else:
        overview_data = transactions.copy()

    if overview_data.empty:

        st.warning(
            "No transactions found for the selected date range."
        )
        st.stop()

    # --------------------------------------------------
    # CALCULATE FILTERED ANALYTICS
    # --------------------------------------------------

    overview_financial = get_financial_summary(
        overview_data
    )

    overview_category = get_category_summary(
        overview_data
    )

    overview_monthly = get_monthly_summary(
        overview_data
    )

    overview_anomaly = get_anomaly_summary(
        overview_data
    )

    # --------------------------------------------------
    # FINANCIAL KPI CARDS
    # --------------------------------------------------

    st.divider()

    st.subheader("Key Financial Indicators")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Income",
        f"{overview_financial['total_income']:,.2f}"
    )

    col2.metric(
        "Total Expenses",
        f"{overview_financial['total_expenses']:,.2f}"
    )

    col3.metric(
        "Net Balance",
        f"{overview_financial['net_balance']:,.2f}"
    )

    col4.metric(
        "Total Transactions",
        f"{overview_financial['total_transactions']:,}"
    )

    # --------------------------------------------------
    # ADDITIONAL FINANCIAL INDICATORS
    # --------------------------------------------------

    st.subheader("Transaction Insights")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Income Transactions",
        f"{overview_financial['income_transactions']:,}"
    )

    col2.metric(
        "Expense Transactions",
        f"{overview_financial['expense_transactions']:,}"
    )

    col3.metric(
        "Detected Anomalies",
        f"{overview_anomaly['anomaly_count']:,}"
    )

    st.divider()

    # --------------------------------------------------
    # MONTHLY INCOME VS EXPENSES
    # --------------------------------------------------

    st.subheader("Monthly Financial Trends")

    if not overview_monthly.empty:

        monthly_chart = overview_monthly.melt(
            id_vars="year_month",
            value_vars=["Income", "Expense"],
            var_name="Transaction Type",
            value_name="Amount"
        )

        fig = px.line(
            monthly_chart,
            x="year_month",
            y="Amount",
            color="Transaction Type",
            markers=True,
            title="Monthly Income vs Expenses",
            color_discrete_map={
                "Income": "#0d9488",
                "Expense": "#2563eb"
            }
        )

        fig.update_layout(
            template="plotly_white",
            height=400,
            hovermode="x unified",
            xaxis_title="Month",
            yaxis_title="Amount",
            legend_title="Transaction Type",
            margin=dict(l=20, r=20, t=60, b=20)
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.divider()

    # --------------------------------------------------
    # NET BALANCE TREND AND CATEGORY SPENDING
    # --------------------------------------------------

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Monthly Net Balance")

        if not overview_monthly.empty:

            net_chart = overview_monthly.copy()

            net_chart["Net Balance"] = (
                net_chart["Income"] - net_chart["Expense"]
            )

            fig = px.bar(
                net_chart,
                x="year_month",
                y="Net Balance",
                title="Monthly Income Minus Expenses",
                color="Net Balance",
                color_continuous_scale=[
                    "#dc2626",
                    "#f8fafc",
                    "#0d9488"
                ]
            )

            fig.update_layout(
                template="plotly_white",
                height=380,
                xaxis_title="Month",
                yaxis_title="Net Balance",
                coloraxis_showscale=False,
                margin=dict(l=15, r=15, t=60, b=20)
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    with col2:

        st.subheader("Top Spending Categories")

        if not overview_category.empty:

            top_categories = (
                overview_category
                .sort_values(
                    "total_spending",
                    ascending=True
                )
                .tail(5)
            )

            fig = px.bar(
                top_categories,
                x="total_spending",
                y="category",
                orientation="h",
                title="Top 5 Spending Categories",
                text="total_spending",
                color="total_spending",
                color_continuous_scale="Blues"
            )

            fig.update_traces(
                texttemplate="%{text:,.0f}",
                textposition="outside"
            )

            fig.update_layout(
                template="plotly_white",
                height=380,
                xaxis_title="Total Spending",
                yaxis_title="Category",
                coloraxis_showscale=False,
                margin=dict(l=15, r=35, t=60, b=20)
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    st.divider()

    # --------------------------------------------------
    # ANOMALY DETECTION SUMMARY
    # --------------------------------------------------

    st.subheader("Anomaly Detection Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Expenses Evaluated",
        f"{overview_anomaly['total_expenses']:,}"
    )

    col2.metric(
        "Normal Transactions",
        f"{overview_anomaly['normal_count']:,}"
    )

    col3.metric(
        "Anomaly Rate",
        f"{overview_anomaly['anomaly_percentage']:.2f}%"
    )

    st.caption(
        "Anomalies are transactions flagged by the Isolation Forest "
        "model. They are potential unusual transactions, not confirmed fraud."
    )

    st.divider()

    # --------------------------------------------------
    # RECENT TRANSACTIONS
    # --------------------------------------------------

    st.subheader("Recent Transactions")

    recent_transactions = (
        overview_data
        .sort_values("date", ascending=False)
        .head(10)
    )

    display_columns = [
        "date",
        "transaction_description",
        "category",
        "type",
        "amount",
        "anomaly_status"
    ]

    st.dataframe(
        recent_transactions[display_columns],
        use_container_width=True,
        hide_index=True,
        column_config={
            "date": st.column_config.DateColumn(
                "Date",
                format="YYYY-MM-DD"
            ),
            "transaction_description": "Description",
            "category": "Category",
            "type": "Transaction Type",
            "amount": st.column_config.NumberColumn(
                "Amount",
                format="%.2f"
            ),
            "anomaly_status": "Anomaly Status"
        }
    )

# spending analysis

elif page == "Spending Analysis":

    st.title("Spending Analysis")

    st.markdown(
        "Understand your spending behaviour, compare categories "
        "and monitor monthly expense trends."
    )

    st.divider()

    # --------------------------------------------------
    # DATE FILTER
    # --------------------------------------------------

    st.subheader("Analysis Period")

    analysis_dates = st.date_input(
        "Select Date Range",
        value=(
            transactions["date"].min().date(),
            transactions["date"].max().date()
        ),
        min_value=transactions["date"].min().date(),
        max_value=transactions["date"].max().date(),
        key="spending_date_filter"
    )

    if len(analysis_dates) == 2:

        start_date, end_date = analysis_dates

        spending_data = transactions[
            transactions["date"].between(
                pd.Timestamp(start_date),
                pd.Timestamp(end_date) + pd.Timedelta(days=1)
                - pd.Timedelta(microseconds=1)
            )
        ].copy()

    else:
        spending_data = transactions.copy()

    if spending_data.empty:

        st.warning(
            "No transactions found for the selected period."
        )
        st.stop()

    # --------------------------------------------------
    # PREPARE SPENDING ANALYTICS
    # --------------------------------------------------

    spending_summary = get_category_summary(
        spending_data
    )

    monthly_spending = get_monthly_summary(
        spending_data
    )

    spending_stats = get_transaction_statistics(
        spending_data
    )

    expense_data = spending_data[
        spending_data["type"] == "Expense"
    ].copy()

    total_spending = expense_data["amount"].sum()

    total_expense_count = len(expense_data)

    # --------------------------------------------------
    # SPENDING KPI CARDS
    # --------------------------------------------------

    st.divider()

    st.subheader("Spending Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Spending",
        f"{total_spending:,.2f}"
    )

    col2.metric(
        "Average Expense",
        f"{spending_stats['average_expense']:,.2f}"
    )

    col3.metric(
        "Median Expense",
        f"{spending_stats['median_expense']:,.2f}"
    )

    col4.metric(
        "Expense Transactions",
        f"{total_expense_count:,}"
    )

    st.divider()

    # --------------------------------------------------
    # CATEGORY SPENDING ANALYSIS
    # --------------------------------------------------

    st.subheader("Category-wise Spending")

    if not spending_summary.empty:

        col1, col2 = st.columns(2)

        # Category distribution

        with col1:

            fig = px.pie(
                spending_summary,
                names="category",
                values="total_spending",
                hole=0.5,
                title="Spending Distribution",
                color_discrete_sequence=px.colors.qualitative.Set2
            )

            fig.update_traces(
                textposition="inside",
                textinfo="percent"
            )

            fig.update_layout(
                template="plotly_white",
                height=420,
                legend_title="Category",
                margin=dict(l=20, r=20, t=60, b=20)
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        # Category comparison

        with col2:

            category_chart = spending_summary.sort_values(
                "total_spending",
                ascending=True
            )

            fig = px.bar(
                category_chart,
                x="total_spending",
                y="category",
                orientation="h",
                title="Total Spending by Category",
                text="total_spending",
                color="total_spending",
                color_continuous_scale="Blues"
            )

            fig.update_traces(
                texttemplate="%{text:,.0f}",
                textposition="outside"
            )

            fig.update_layout(
                template="plotly_white",
                height=420,
                xaxis_title="Total Spending",
                yaxis_title="Category",
                coloraxis_showscale=False,
                margin=dict(l=20, r=40, t=60, b=20)
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    else:

        st.info(
            "No expense transactions are available "
            "for the selected period."
        )

    st.divider()

    # --------------------------------------------------
    # MONTHLY SPENDING TREND
    # --------------------------------------------------

    st.subheader("Monthly Spending Trend")

    if not monthly_spending.empty:

        fig = px.area(
            monthly_spending,
            x="year_month",
            y="Expense",
            title="Monthly Expense Trend",
            markers=True,
            color_discrete_sequence=["#2563eb"]
        )

        fig.update_layout(
            template="plotly_white",
            height=400,
            xaxis_title="Month",
            yaxis_title="Total Expenses",
            hovermode="x unified",
            margin=dict(l=20, r=20, t=60, b=20)
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.divider()

    # --------------------------------------------------
    # DETAILED CATEGORY ANALYSIS
    # --------------------------------------------------

    st.subheader("Detailed Category Analysis")

    if not spending_summary.empty:

        detailed_categories = spending_summary.sort_values(
            "total_spending",
            ascending=False
        ).copy()

        st.dataframe(
            detailed_categories,
            use_container_width=True,
            hide_index=True,
            column_config={
                "category": "Category",
                "total_spending": st.column_config.NumberColumn(
                    "Total Spending",
                    format="%.2f"
                ),
                "transaction_count": st.column_config.NumberColumn(
                    "Transactions",
                    format="%d"
                ),
                "average_spending": st.column_config.NumberColumn(
                    "Average Expense",
                    format="%.2f"
                ),
                "percentage": st.column_config.NumberColumn(
                    "Spending Share",
                    format="%.2f%%"
                )
            }
        )

    st.divider()

    # --------------------------------------------------
    # AUTOMATIC SPENDING INSIGHTS
    # --------------------------------------------------

    st.subheader("Spending Insights")

    if not spending_summary.empty and total_spending > 0:

        highest_category = spending_summary.sort_values(
            "total_spending",
            ascending=False
        ).iloc[0]

        lowest_category = spending_summary.sort_values(
            "total_spending",
            ascending=True
        ).iloc[0]

        col1, col2 = st.columns(2)

        with col1:

            st.info(
                f"**Highest Spending Category**\n\n"
                f"{highest_category['category']} accounts for "
                f"{highest_category['percentage']:.2f}% of "
                f"your total expenses."
            )

        with col2:

            st.info(
                f"**Lowest Spending Category**\n\n"
                f"{lowest_category['category']} accounts for "
                f"{lowest_category['percentage']:.2f}% of "
                f"your total expenses."
            )

        st.write(
            f"Your average expense is "
            f"**{spending_stats['average_expense']:,.2f}**, "
            f"while your largest individual expense is "
            f"**{spending_stats['maximum_expense']:,.2f}**."
        )

    else:

        st.info(
            "There is not enough expense data to generate "
            "spending insights for this period."
        )


# Anomaly Monitoring

# Anomaly Monitoring

elif page == "Anomaly Monitoring":

    st.title("Anomaly Monitoring")

    st.markdown(
        "Monitor unusual expense transactions detected by "
        "three Isolation Forest models."
    )

    st.divider()

    # --------------------------------------------------
    # PREPARE ANOMALY DATA
    # --------------------------------------------------

    expense_data = transactions[
        transactions["type"] == "Expense"
    ].copy()

    # V3 is the selected final model
    anomaly_data = expense_data[
        expense_data["anomaly_v3"] == -1
    ].copy()

    normal_data = expense_data[
        expense_data["anomaly_v3"] == 1
    ].copy()

    total_evaluated = len(expense_data)
    total_anomalies = len(anomaly_data)
    total_normal = len(normal_data)

    anomaly_percentage = (
        (total_anomalies / total_evaluated) * 100
        if total_evaluated > 0 else 0
    )

    # --------------------------------------------------
    # KEY ANOMALY INDICATORS
    # --------------------------------------------------

    st.subheader("Anomaly Detection Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Expenses Evaluated",
        f"{total_evaluated:,}"
    )

    col2.metric(
        "Normal Transactions",
        f"{total_normal:,}"
    )

    col3.metric(
        "Anomalies Detected",
        f"{total_anomalies:,}"
    )

    col4.metric(
        "Anomaly Rate",
        f"{anomaly_percentage:.2f}%"
    )

    st.caption(
        "Only expense transactions are evaluated. Income transactions "
        "are excluded from anomaly detection."
    )

    st.divider()

    # --------------------------------------------------
    # MODEL COMPARISON
    # --------------------------------------------------

    st.subheader("Isolation Forest Model Comparison")

    model_results = []

    for model_name, column in [
        ("Model V1", "anomaly_v1"),
        ("Model V2", "anomaly_v2"),
        ("Model V3", "anomaly_v3")
    ]:

        predictions = expense_data[column].dropna()

        evaluated_count = len(predictions)

        anomaly_count = (predictions == -1).sum()

        normal_count = (predictions == 1).sum()

        percentage = (
            (anomaly_count / evaluated_count) * 100
            if evaluated_count > 0 else 0
        )

        model_results.append({
            "Model": model_name,
            "Evaluated Transactions": evaluated_count,
            "Normal": normal_count,
            "Anomalies": anomaly_count,
            "Anomaly Rate (%)": percentage
        })

    model_comparison = pd.DataFrame(model_results)

    st.dataframe(
        model_comparison,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Anomaly Rate (%)": st.column_config.NumberColumn(
                "Anomaly Rate",
                format="%.2f%%"
            )
        }
    )

    fig = px.bar(
        model_comparison,
        x="Model",
        y="Anomalies",
        color="Model",
        text="Anomalies",
        title="Anomalies Detected by Each Model",
        color_discrete_sequence=px.colors.qualitative.Set2
    )

    fig.update_layout(
        template="plotly_white",
        height=350,
        showlegend=False,
        xaxis_title="Isolation Forest Model",
        yaxis_title="Number of Anomalies"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.caption(
        "Model V3 is used as the final model. Model comparison shows "
        "the number of transactions flagged by each model, not model accuracy."
    )

    st.divider()

    # --------------------------------------------------
    # ANOMALY DISTRIBUTION
    # --------------------------------------------------

    st.subheader("Anomaly Distribution")

    col1, col2 = st.columns(2)

    with col1:

        anomaly_chart = pd.DataFrame({
            "Status": ["Normal", "Anomaly"],
            "Count": [total_normal, total_anomalies]
        })

        fig = px.pie(
            anomaly_chart,
            names="Status",
            values="Count",
            hole=0.5,
            title="Normal vs Anomalous Expenses",
            color="Status",
            color_discrete_map={
                "Normal": "#0d9488",
                "Anomaly": "#dc2626"
            }
        )

        fig.update_layout(
            template="plotly_white",
            height=380
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with col2:

        st.markdown("**Anomaly Counts by Category**")

        if not anomaly_data.empty:

            category_anomalies = (
                anomaly_data
                .groupby("category")
                .size()
                .reset_index(name="Anomaly Count")
                .sort_values(
                    "Anomaly Count",
                    ascending=True
                )
            )

            fig = px.bar(
                category_anomalies,
                x="Anomaly Count",
                y="category",
                orientation="h",
                text="Anomaly Count",
                title="V3 Anomalies by Category",
                color="Anomaly Count",
                color_continuous_scale="Reds"
            )

            fig.update_layout(
                template="plotly_white",
                height=380,
                xaxis_title="Number of Anomalies",
                yaxis_title="Category",
                coloraxis_showscale=False
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.info("No anomalies detected.")

    st.divider()

    # --------------------------------------------------
    # AMOUNT COMPARISON
    # --------------------------------------------------

    st.subheader("Normal vs Anomalous Expense Amounts")

    if not anomaly_data.empty and not normal_data.empty:

        amount_comparison = pd.DataFrame({
            "Transaction Status": [
                "Normal",
                "Anomaly"
            ],
            "Average Amount": [
                normal_data["amount"].mean(),
                anomaly_data["amount"].mean()
            ],
            "Maximum Amount": [
                normal_data["amount"].max(),
                anomaly_data["amount"].max()
            ]
        })

        st.dataframe(
            amount_comparison,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Average Amount": st.column_config.NumberColumn(
                    format="%.2f"
                ),
                "Maximum Amount": st.column_config.NumberColumn(
                    format="%.2f"
                )
            }
        )

        fig = px.box(
            expense_data.assign(
                Model_Status=expense_data["anomaly_v3"].map({
                    1: "Normal",
                    -1: "Anomaly"
                })
            ).dropna(subset=["Model_Status"]),
            x="Model_Status",
            y="amount",
            color="Model_Status",
            title="Expense Amount Distribution",
            color_discrete_map={
                "Normal": "#0d9488",
                "Anomaly": "#dc2626"
            }
        )

        fig.update_layout(
            template="plotly_white",
            height=400,
            xaxis_title="Transaction Status",
            yaxis_title="Expense Amount",
            showlegend=False
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:

        st.info(
            "Not enough normal and anomalous transactions "
            "to compare expense amounts."
        )

    st.divider()

    # --------------------------------------------------
    # DETECTED ANOMALOUS TRANSACTIONS
    # --------------------------------------------------

    st.subheader("Detected Anomalous Transactions")

    st.write(
        f"Model V3 identified **{total_anomalies}** "
        "potentially unusual expense transactions."
    )

    if not anomaly_data.empty:

        display_columns = [
            "transaction_id",
            "date",
            "transaction_description",
            "category",
            "amount",
            "anomaly_v1",
            "anomaly_v2",
            "anomaly_v3",
            "anomaly_status"
        ]

        st.dataframe(
            anomaly_data[display_columns].sort_values(
                "amount",
                ascending=False
            ),
            use_container_width=True,
            hide_index=True,
            column_config={
                "transaction_id": "Transaction ID",
                "date": st.column_config.DateColumn(
                    "Date",
                    format="YYYY-MM-DD"
                ),
                "transaction_description": "Description",
                "category": "Category",
                "amount": st.column_config.NumberColumn(
                    "Amount",
                    format="%.2f"
                ),
                "anomaly_v1": "Model V1",
                "anomaly_v2": "Model V2",
                "anomaly_v3": "Model V3",
                "anomaly_status": "Final Status"
            }
        )

    else:

        st.success("No anomalous transactions detected.")

    st.info(
        "Important: An anomaly is a transaction flagged by a machine "
        "learning model as unusual compared with the patterns in the "
        "dataset. It does not automatically indicate fraud or an error."
    )


# transaction Explorer

# Transaction Explorer

elif page == "Transaction Explorer":

    st.title("Transaction Explorer")

    st.markdown(
        "Search, filter, analyse and export your transaction records."
    )

    st.divider()

    # --------------------------------------------------
    # PREPARE DATA
    # --------------------------------------------------

    filtered_data = transactions.copy()

    # --------------------------------------------------
    # FILTERS
    # --------------------------------------------------

    st.subheader("Transaction Filters")

    col1, col2 = st.columns(2)

    with col1:

        transaction_types = ["All"] + sorted(
            transactions["type"].dropna().unique().tolist()
        )

        selected_type = st.selectbox(
            "Transaction Type",
            transaction_types
        )

    with col2:

        categories = ["All"] + sorted(
            transactions["category"].dropna().unique().tolist()
        )

        selected_category = st.selectbox(
            "Category",
            categories
        )

    col1, col2 = st.columns(2)

    with col1:

        anomaly_options = [
            "All",
            "Normal",
            "Anomaly",
            "Not evaluated"
        ]

        selected_anomaly = st.selectbox(
            "Anomaly Status",
            anomaly_options
        )

    with col2:

        search_text = st.text_input(
            "Search Transaction Description",
            placeholder="Enter a keyword..."
        )

    # --------------------------------------------------
    # DATE RANGE FILTER
    # --------------------------------------------------

    min_date = transactions["date"].min().date()
    max_date = transactions["date"].max().date()

    selected_dates = st.date_input(
        "Transaction Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        key="explorer_date_filter"
    )

    # --------------------------------------------------
    # AMOUNT RANGE FILTER
    # --------------------------------------------------

    min_amount = float(transactions["amount"].min())
    max_amount = float(transactions["amount"].max())

    amount_range = st.slider(
        "Transaction Amount Range",
        min_value=min_amount,
        max_value=max_amount,
        value=(min_amount, max_amount),
        step=100.0
    )

    # --------------------------------------------------
    # APPLY FILTERS
    # --------------------------------------------------

    if selected_type != "All":

        filtered_data = filtered_data[
            filtered_data["type"] == selected_type
        ]

    if selected_category != "All":

        filtered_data = filtered_data[
            filtered_data["category"] == selected_category
        ]

    if selected_anomaly != "All":

        filtered_data = filtered_data[
            filtered_data["anomaly_status"] == selected_anomaly
        ]

    if search_text:

        filtered_data = filtered_data[
            filtered_data["transaction_description"]
            .fillna("")
            .str.contains(
                search_text,
                case=False,
                regex=False
            )
        ]

    if len(selected_dates) == 2:

        start_date, end_date = selected_dates

        filtered_data = filtered_data[
            filtered_data["date"].between(
                pd.Timestamp(start_date),
                pd.Timestamp(end_date) + pd.Timedelta(days=1)
                - pd.Timedelta(microseconds=1)
            )
        ]

    filtered_data = filtered_data[
        filtered_data["amount"].between(
            amount_range[0],
            amount_range[1]
        )
    ]

    # --------------------------------------------------
    # FILTERED RESULTS SUMMARY
    # --------------------------------------------------

    st.divider()

    st.subheader("Filtered Transaction Results")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Matching Transactions",
        f"{len(filtered_data):,}"
    )

    col2.metric(
        "Total Transaction Amount",
        f"{filtered_data['amount'].sum():,.2f}"
    )

    col3.metric(
        "Average Transaction Amount",
        f"{filtered_data['amount'].mean():,.2f}"
        if not filtered_data.empty else "0.00"
    )

    # --------------------------------------------------
    # TRANSACTION TABLE
    # --------------------------------------------------

    st.divider()

    display_columns = [
        "transaction_id",
        "date",
        "transaction_description",
        "category",
        "type",
        "amount",
        "anomaly_status"
    ]

    if not filtered_data.empty:

        st.dataframe(
            filtered_data[display_columns].sort_values(
                "date",
                ascending=False
            ),
            use_container_width=True,
            hide_index=True,
            column_config={
                "transaction_id": "Transaction ID",
                "date": st.column_config.DateColumn(
                    "Date",
                    format="YYYY-MM-DD"
                ),
                "transaction_description": "Description",
                "category": "Category",
                "type": "Transaction Type",
                "amount": st.column_config.NumberColumn(
                    "Amount",
                    format="%.2f"
                ),
                "anomaly_status": "Anomaly Status"
            }
        )

    else:

        st.warning(
            "No transactions match the selected filters."
        )

    # --------------------------------------------------
    # CSV EXPORT
    # --------------------------------------------------

    st.divider()

    st.subheader("Export Transactions")

    if not filtered_data.empty:

        csv_data = filtered_data[display_columns].to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="Download Filtered Transactions (CSV)",
            data=csv_data,
            file_name="filtered_transactions.csv",
            mime="text/csv"
        )

    else:

        st.info(
            "No data available to export. Adjust your filters."
        )

# Add Transaction

elif page == "Add Transaction":

    st.title("Add New Transaction")

    st.markdown(
        "Enter a transaction to save it to the database "
        "and generate anomaly predictions."
    )

    st.divider()

    # --------------------------------------------------
    # CATEGORY OPTIONS
    # --------------------------------------------------

    category_options = [
        "Food & Drink",
        "Rent",
        "Travel",
        "Utilities",
        "Health & Fitness",
        "Shopping",
        "Entertainment",
        "Salary",
        "Investment",
        "Other"
    ]

    # --------------------------------------------------
    # DISPLAY SUCCESS OR ERROR MESSAGES
    # --------------------------------------------------

    if "saved_transaction_details" in st.session_state:

        st.success("Transaction saved successfully!")

        st.subheader("Saved Transaction Details")

        st.json(
            st.session_state["saved_transaction_details"]
        )

        del st.session_state["saved_transaction_details"]

        st.divider()

    if "transaction_error" in st.session_state:

        st.error(st.session_state["transaction_error"])

        del st.session_state["transaction_error"]

    # --------------------------------------------------
    # FORM SUBMISSION CALLBACK
    # --------------------------------------------------

    def save_transaction():

        try:

            new_transaction = {
                "date": st.session_state["transaction_date"],
                "transaction_description": (
                    st.session_state["transaction_description"].strip()
                ),
                "category": st.session_state["category"],
                "amount": float(st.session_state["amount"]),
                "type": st.session_state["transaction_type"]
            }

            # Validate description
            if not new_transaction["transaction_description"]:

                st.session_state["transaction_error"] = (
                    "Please enter a transaction description."
                )
                return

            # Save transaction and generate predictions
            saved_transaction = add_transaction(
                new_transaction
            )

            # Store saved transaction details
            st.session_state["saved_transaction_details"] = {
                key: str(value)
                for key, value in saved_transaction.items()
            }

            # Clear cached database data
            st.cache_data.clear()

            # RESET FORM FIELDS
            st.session_state["transaction_date"] = (
                pd.Timestamp.today().date()
            )

            st.session_state["transaction_description"] = ""

            st.session_state["transaction_type"] = "Expense"

            st.session_state["category"] = category_options[0]

            st.session_state["amount"] = 100.00

        except Exception as e:

            st.session_state["transaction_error"] = (
                f"Unable to save transaction: {e}"
            )

    # --------------------------------------------------
    # TRANSACTION FORM
    # --------------------------------------------------

    st.subheader("Transaction Information")

    with st.form("transaction_form"):

        transaction_date = st.date_input(
            "Transaction Date",
            key="transaction_date"
        )

        transaction_description = st.text_input(
            "Transaction Description",
            placeholder="e.g. Grocery shopping",
            key="transaction_description"
        )

        col1, col2 = st.columns(2)

        with col1:

            transaction_type = st.selectbox(
                "Transaction Type",
                ["Expense", "Income"],
                key="transaction_type"
            )

        with col2:

            category = st.selectbox(
                "Category",
                category_options,
                key="category"
            )

        amount = st.number_input(
            "Amount",
            min_value=0.01,
            value=100.00,
            step=100.00,
            format="%.2f",
            key="amount"
        )

        st.caption(
            "Only expense transactions are evaluated by "
            "the Isolation Forest models."
        )

        submitted = st.form_submit_button(
            "Save Transaction",
            use_container_width=True,
            on_click=save_transaction
        )
# Footer

st.sidebar.divider()

st.sidebar.caption(
    "Expense Intelligence System"
)