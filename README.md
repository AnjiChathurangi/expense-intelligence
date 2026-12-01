# Expense Intelligence System

An end-to-end Data Science and Machine Learning application that analyses financial transactions and identifies potentially unusual expense patterns using the Isolation Forest algorithm.

The system combines Python-based data processing, machine learning, PostgreSQL database integration, and an interactive Streamlit dashboard to provide financial insights and anomaly monitoring.

## Project Overview

The Expense Intelligence System demonstrates a complete Data Science workflow, from raw transaction data processing and exploratory analysis to machine learning model development, database integration, and interactive application development.

The application analyses historical financial transactions, identifies potentially unusual expense patterns, compares multiple anomaly detection models, and presents financial insights through an interactive dashboard.

## Key Features

- Financial transaction data processing and cleaning
- Exploratory Data Analysis (EDA)
- Date-based feature engineering
- Three Isolation Forest anomaly detection models
- Model comparison and anomaly monitoring
- PostgreSQL database integration
- Transaction insertion and prediction pipeline
- Interactive Streamlit dashboard
- Spending analysis and financial summaries
- Transaction filtering and CSV export

## Technologies Used

| Area | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Data Visualisation | Matplotlib, Seaborn, Plotly |
| Machine Learning | Scikit-learn |
| Anomaly Detection | Isolation Forest |
| Database | PostgreSQL |
| Database Connectivity | SQLAlchemy, Psycopg2 |
| Dashboard | Streamlit |
| Model Storage | Joblib |

## Project Architecture

The application follows a modular architecture:

1. **Data Layer:** Stores raw and processed transaction datasets.
2. **Data Processing:** Cleans transaction data and prepares features.
3. **Machine Learning:** Trains and applies three Isolation Forest models.
4. **Database Layer:** Stores transaction records and anomaly predictions in PostgreSQL.
5. **Service Layer:** Handles transaction validation, insertion, and prediction workflows.
6. **Analysis Layer:** Generates financial summaries and spending insights.
7. **Presentation Layer:** Displays results through the Streamlit dashboard.

## Dataset Description

The project uses a synthetic personal finance transaction dataset containing 1,500 records covering January 2020 to December 2024.

The dataset includes:

- Transaction Date
- Transaction Description
- Category
- Amount
- Transaction Type

Transaction types include Expense and Income.

The dataset is synthetic and is used for demonstrating financial analysis and anomaly detection techniques.

## Data Processing and Feature Engineering

The preprocessing workflow includes:

- Standardising column names
- Handling transaction dates
- Preparing numerical and categorical features
- Separating expense and income transactions
- Creating date-based features

Cyclical date features were created to represent monthly and weekly patterns:

- Month sine and cosine
- Day-of-week sine and cosine

These features represent recurring time patterns while accounting for the cyclical nature of calendar values.

## Machine Learning: Anomaly Detection

The project uses the Isolation Forest algorithm to identify potentially unusual expense transactions.

Only expense transactions are evaluated. Income transactions are excluded from anomaly detection.

Three models were developed:

### Model V1: Amount-Based Model

Uses transaction amount as the primary feature.

### Model V2: Amount and Category Model

Uses transaction amount and one-hot encoded transaction categories.

### Model V3: Enhanced Feature Model

Uses transaction amount, category features, and cyclical date features.

### Model Configuration

- Algorithm: Isolation Forest
- Contamination: 0.02
- Random State: 42

### Model Comparison

| Model | Features | Detected Anomalies |
|---|---|---:|
| V1 | Transaction Amount | 24 |
| V2 | Amount + Category | 25 |
| V3 | Amount + Category + Date Features | 25 |

Model V3 was selected as the final model.

The models identify potential statistical anomalies. These predictions do not establish fraud or confirm that a transaction is genuinely suspicious. Since the dataset does not contain verified anomaly labels, the anomaly counts should not be interpreted as model accuracy.

## Database Integration

PostgreSQL is used to store transaction records and machine learning predictions.

The database contains:

- Transaction details
- Model V1 predictions
- Model V2 predictions
- Model V3 predictions
- Final anomaly status

The application also supports adding new transactions through the dashboard. New expense transactions are passed through the saved machine learning models before their predictions are stored.

## Interactive Dashboard

The Streamlit application contains five main sections.

### 1. Dashboard Overview

- Financial summary KPIs
- Income and expense trends
- Monthly net balance
- Top spending categories
- Recent transactions
- Date filtering

### 2. Spending Analysis

- Category-wise spending analysis
- Monthly financial summaries
- Spending comparisons
- Transaction statistics

### 3. Anomaly Monitoring

- Anomaly detection summary
- Model V1, V2, and V3 comparison
- Normal versus anomalous transaction distribution
- Anomaly analysis by category
- Transaction amount comparisons
- Detected anomaly records

### 4. Transaction Explorer

- Transaction search
- Date range filtering
- Category filtering
- Transaction type filtering
- Anomaly status filtering
- Amount range filtering
- CSV export

### 5. Add Transaction

- Add new financial transactions
- Input validation
- PostgreSQL insertion
- Automatic anomaly predictions
- Saved transaction confirmation




Dashboard Screenshots

1. Dashboard Overview
![Dashboard Overview](screenshots/dashboard_overview.png)


2. Spending Analysis
![Spending Analysis](screenshots/spending_analysis.png)


3. Anomaly Monitoring
![Anomaly Monitoring](screenshots/anomaly_monitoring.png)


4. Transaction Explorer
![Transaction Explorer](screenshots/transaction_explorer.png)


5. Add Transaction
![Add Transaction](screenshots/add_transaction.png)



## Project Structure

```text
expense-intelligence/
│
├── dashboard/
│   └── app.py
│
├── data/
│   ├── raw/
│   │   └── personal_finance.csv
│   └── processed/
│       ├── cleaned_transactions.csv
│       └── transactions_with_anomalies.csv
│
├── models/
│   └── saved_models/
│       ├── model_v1.joblib
│       ├── model_v2.joblib
│       ├── model_v2_features.joblib
│       ├── model_v3.joblib
│       └── model_v3_features.joblib
│
├── notebooks/
│   └── 01_data_understanding.ipynb
│
├── sql/
│   ├── analysis.sql
│   └── schema.sql
│
├── src/
│   ├── analysis/
│   │   └── spending_analysis.py
│   ├── database/
│   │   └── transaction_repository.py
│   ├── features/
│   │   └── feature_engineering.py
│   ├── models/
│   │   ├── anomaly_detection.py
│   │   └── prediction.py
│   ├── services/
│   │   └── transaction_service.py
│   ├── db_connection.py
│   └── __init__.py
│
├── sql/
├── .env.example
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt
```

## Installation and Setup

### Prerequisites

- Python 3.10 or later
- PostgreSQL
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/expense-intelligence.git

cd expense-intelligence
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the environment.

**Windows:**

```bash
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a reference.

Example:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=expense_intelligence
DB_USER=your_username
DB_PASSWORD=your_password
```

Replace the example values with your own PostgreSQL credentials.

Never commit your actual `.env` file or database credentials to GitHub.

### 5. Set Up PostgreSQL

1. Start PostgreSQL.
2. Create a database named `expense_intelligence`.
3. Execute the SQL statements in `sql/schema.sql` to create the required transactions table.
4. Import the processed transaction dataset from `data/processed/transactions_with_anomalies.csv` into the transactions table.
5. Ensure the database connection details match your `.env` configuration.

### 6. Run the Application

From the project root, execute:

```bash
streamlit run dashboard/app.py
```

The application will open in your default browser.

## Future Improvements

- More advanced anomaly detection techniques
- Model performance evaluation using labelled financial data
- Automated model retraining
- Improved transaction categorisation
- Advanced financial forecasting
- Cloud deployment
- User authentication and multi-user support

## Disclaimer

This project uses synthetic financial transaction data for educational and demonstration purposes.

Anomaly detection results represent statistically unusual patterns and should not be interpreted as confirmed fraudulent activity.

## Author

Developed as an end-to-end Data Science and Machine Learning portfolio project.