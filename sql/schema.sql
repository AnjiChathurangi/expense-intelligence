
-- Expense Intelligence System
-- Database table definition

CREATE TABLE IF NOT EXISTS transactions (
    transaction_id SERIAL PRIMARY KEY,
    date DATE NOT NULL,
    transaction_description TEXT,
    category VARCHAR(100),
    amount NUMERIC(12, 2) NOT NULL,
    type VARCHAR(20),
    anomaly_v1 SMALLINT,
    anomaly_v2 SMALLINT,
    anomaly_v3 SMALLINT,
    anomaly_status VARCHAR(20)
);
