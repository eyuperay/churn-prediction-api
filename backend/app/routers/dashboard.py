from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app import crud, schemas
from app.database import get_db

router = APIRouter()

@router.get("/stats", response_model=schemas.DashboardStats)
def get_dashboard_stats(db: Session = Depends(get_db)):
    """Get dashboard statistics"""
    return crud.get_dashboard_stats(db)

@router.get("/summary")
def get_summary(db: Session = Depends(get_db)):
    """Get summary statistics"""
    stats = crud.get_dashboard_stats(db)
    return {
        "total_customers": stats["total_customers"],
        "at_risk_customers": stats["high_risk_customers"],
        "churn_rate": stats["churn_rate"],
        "average_risk_score": stats["average_risk_score"],
        "predictions_today": stats["predictions_today"]
    }
