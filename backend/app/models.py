from sqlalchemy import Column, Integer, String, Date, Boolean, DECIMAL, Text, ForeignKey, TIMESTAMP, DateTime
from sqlalchemy.sql import func
from app.database import Base

class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(String(50), unique=True, nullable=False)
    age = Column(Integer)
    gender = Column(String(20))
    income = Column(DECIMAL(10, 2))
    tenure_months = Column(Integer)
    total_purchases = Column(Integer)
    avg_order_value = Column(DECIMAL(10, 2))
    total_spent = Column(DECIMAL(10, 2))
    days_since_last_purchase = Column(Integer)
    active_days = Column(Integer)
    support_tickets = Column(Integer)
    support_resolution_hours = Column(Integer)
    subscription_type = Column(String(50))
    payment_method = Column(String(50))
    is_active = Column(Boolean, default=True)
    churn_risk_score = Column(DECIMAL(5, 2))
    churn_prediction = Column(Boolean, default=False)
    last_prediction_date = Column(TIMESTAMP)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

class PredictionLog(Base):
    __tablename__ = "predictions_log"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(String(50), nullable=False)
    churn_probability = Column(DECIMAL(5, 2))
    churn_prediction = Column(Boolean)
    prediction_date = Column(TIMESTAMP, server_default=func.now())
    model_version = Column(String(50))
