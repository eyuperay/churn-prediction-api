from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from app import models
from app.database import engine
from app.routers import predictions, customers, dashboard

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Churn Prediction API", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(predictions.router, prefix="/api/predict", tags=["Predictions"])
app.include_router(customers.router, prefix="/api/customers", tags=["Customers"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["Dashboard"])

@app.get("/")
def root():
    return {"message": "Churn Prediction API", "version": "1.0"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "churn-prediction-api"}
