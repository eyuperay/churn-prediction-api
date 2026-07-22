-- Database initialization for Churn Prediction

CREATE TABLE IF NOT EXISTS customers (
    id SERIAL PRIMARY KEY,
    customer_id VARCHAR(50) UNIQUE NOT NULL,
    age INTEGER,
    gender VARCHAR(20),
    income DECIMAL(10,2),
    tenure_months INTEGER,
    total_purchases INTEGER,
    avg_order_value DECIMAL(10,2),
    total_spent DECIMAL(10,2),
    days_since_last_purchase INTEGER,
    active_days INTEGER,
    support_tickets INTEGER,
    support_resolution_hours INTEGER,
    subscription_type VARCHAR(50),
    payment_method VARCHAR(50),
    is_active BOOLEAN DEFAULT TRUE,
    churn_risk_score DECIMAL(5,2),
    churn_prediction BOOLEAN DEFAULT FALSE,
    last_prediction_date TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_customers_customer_id ON customers(customer_id);
CREATE INDEX idx_customers_risk_score ON customers(churn_risk_score);
CREATE INDEX idx_customers_active ON customers(is_active);

CREATE TABLE IF NOT EXISTS predictions_log (
    id SERIAL PRIMARY KEY,
    customer_id VARCHAR(50) NOT NULL,
    churn_probability DECIMAL(5,2),
    churn_prediction BOOLEAN,
    prediction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    model_version VARCHAR(50)
);

CREATE INDEX idx_predictions_customer ON predictions_log(customer_id);
CREATE INDEX idx_predictions_date ON predictions_log(prediction_date);
