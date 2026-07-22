from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List

class CustomerBase(BaseModel):
    customer_id: str
    age: Optional[int] = None
    gender: Optional[str] = None
    income: Optional[float] = None
    tenure_months: int
    total_purchases: int
    avg_order_value: float
    total_spent: float
    days_since_last_purchase: int
    active_days: int
    support_tickets: int
    support_resolution_hours: int
    subscription_type: Optional[str] = None
    payment_method: Optional[str] = None

class CustomerCreate(CustomerBase):
    pass

class CustomerUpdate(BaseModel):
    age: Optional[int] = None
    gender: Optional[str] = None
    income: Optional[float] = None
    tenure_months: Optional[int] = None
    total_purchases: Optional[int] = None
    avg_order_value: Optional[float] = None
    total_spent: Optional[float] = None
    days_since_last_purchase: Optional[int] = None
    active_days: Optional[int] = None
    support_tickets: Optional[int] = None
    support_resolution_hours: Optional[int] = None
    subscription_type: Optional[str] = None
    payment_method: Optional[str] = None
    is_active: Optional[bool] = None

class CustomerResponse(CustomerBase):
    id: int
    is_active: bool
    churn_risk_score: Optional[float] = None
    churn_prediction: Optional[bool] = None
    last_prediction_date: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True

class PredictionRequest(BaseModel):
    customer_id: str
    age: Optional[int] = None
    gender: Optional[str] = None
    income: Optional[float] = None
    tenure_months: int
    total_purchases: int
    avg_order_value: float
    total_spent: float
    days_since_last_purchase: int
    active_days: int
    support_tickets: int
    support_resolution_hours: int
    subscription_type: Optional[str] = None
    payment_method: Optional[str] = None

class BatchPredictionRequest(BaseModel):
    customers: List[PredictionRequest]

class PredictionResponse(BaseModel):
    customer_id: str
    churn_probability: float
    churn_prediction: bool
    risk_level: str  # Low, Medium, High
    prediction_date: datetime
    model_version: str

class DashboardStats(BaseModel):
    total_customers: int
    high_risk_customers: int
    medium_risk_customers: int
    low_risk_customers: int
    churn_rate: float
    average_risk_score: float
    customers_at_risk: List[CustomerResponse]
    predictions_today: int

class ModelInfo(BaseModel):
    model_version: str
    features: List[str]
    feature_importance: dict
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    last_training_date: datetime
