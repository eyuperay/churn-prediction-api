from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app import crud, schemas
from app.database import get_db

router = APIRouter()

@router.get("/", response_model=List[schemas.CustomerResponse])
def read_customers(
    skip: int = 0,
    limit: int = 100,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """Get customers"""
    customers = crud.get_customers(db, skip, limit, is_active)
    return customers

@router.get("/{customer_id}", response_model=schemas.CustomerResponse)
def read_customer(customer_id: str, db: Session = Depends(get_db)):
    """Get customer details"""
    customer = crud.get_customer(db, customer_id)
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer

@router.post("/", response_model=schemas.CustomerResponse)
def create_customer(
    customer: schemas.CustomerCreate,
    db: Session = Depends(get_db)
):
    """Create a new customer"""
    existing = crud.get_customer(db, customer.customer_id)
    if existing:
        raise HTTPException(status_code=400, detail="Customer already exists")
    return crud.create_customer(db, customer)

@router.put("/{customer_id}", response_model=schemas.CustomerResponse)
def update_customer(
    customer_id: str,
    customer: schemas.CustomerUpdate,
    db: Session = Depends(get_db)
):
    """Update customer details"""
    db_customer = crud.update_customer(db, customer_id, customer)
    if db_customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    return db_customer

@router.get("/risk/high", response_model=List[schemas.CustomerResponse])
def get_high_risk_customers(
    threshold: float = Query(0.7, ge=0, le=1),
    db: Session = Depends(get_db)
):
    """Get high risk customers"""
    return crud.get_high_risk_customers(db, threshold)
