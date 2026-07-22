# Churn Prediction API

An end-to-end customer churn prediction platform built with FastAPI, PostgreSQL, Scikit-learn, Docker, and JavaScript.

The system analyzes customer data, predicts churn probability, calculates risk scores, and classifies customers into High, Medium, and Low risk levels.

It includes a REST API, machine learning pipeline, PostgreSQL database, and web dashboard.

## Features

* Customer management through FastAPI
* Individual customer churn prediction
* Batch prediction for all customers
* Churn probability calculation
* High, Medium, and Low risk classification
* Prediction history
* Dashboard statistics
* Risk distribution charts
* Model retraining
* Model performance metrics
* PostgreSQL database
* Docker Compose deployment
* FastAPI Swagger documentation

Customer CRUD operations are handled through the FastAPI API. The frontend dashboard is used for monitoring, visualization, and prediction operations.

## Architecture

```text
Frontend Dashboard
       |
       v
FastAPI Backend
       |
       +---------> PostgreSQL
       |
       +---------> ML Model
                       ^
                       |
                  ML Trainer
```

## Technology Stack

### Backend

* Python
* FastAPI
* Uvicorn
* SQLAlchemy
* Pydantic

### Database

* PostgreSQL

### Machine Learning

* Scikit-learn
* Pandas
* NumPy
* Random Forest
* StandardScaler

### Frontend

* HTML
* CSS
* JavaScript
* Chart.js

### Infrastructure

* Docker
* Docker Compose

## Machine Learning Pipeline

```text
Customer Data
     |
     v
Feature Preparation
     |
     v
Categorical Encoding
     |
     v
Train/Test Split
     |
     v
Feature Scaling
     |
     v
Random Forest
     |
     v
Model Evaluation
     |
     v
Save Model Artifacts
```

The model uses customer demographic, financial, subscription, purchase, and support-related features.

Main features include:

* Age
* Income
* Tenure
* Total purchases
* Average order value
* Total spent
* Days since last purchase
* Active days
* Support tickets
* Support resolution hours
* Subscription type
* Payment method

## Project Structure

```text
churn-prediction-api/
|
├── backend/
│   ├── app/
│   │   ├── routers/
│   │   ├── utils/
│   │   ├── crud.py
│   │   ├── database.py
│   │   ├── main.py
│   │   ├── models.py
│   │   └── schemas.py
│   │
│   ├── models/
│   ├── Dockerfile
│   └── requirements.txt
|
├── frontend/
│   ├── static/
│   │   ├── css/
│   │   └── js/
│   ├── templates/
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
|
├── ml/
│   ├── data_preparation.py
│   ├── train_model.py
│   ├── model_evaluation.py
│   ├── Dockerfile
│   └── requirements.txt
|
├── scripts/
│   ├── init_db.sql
│   └── sample_data.sql
|
├── docker-compose.yml
├── .env
├── .gitignore
└── README.md
```

## Docker Services

The application consists of four Docker services.

| Service    | Description            | Port |
| ---------- | ---------------------- | ---- |
| db         | PostgreSQL database    | 5432 |
| backend    | FastAPI application    | 8000 |
| ml_trainer | Model training service | -    |
| frontend   | Web dashboard          | 8080 |

## Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/churn-prediction-api.git
cd churn-prediction-api
```

Create and configure the `.env` file:

```env
DATABASE_URL=postgresql://churn_user:churn_secure_pass@db:5432/churn_db
SECRET_KEY=your-secret-key-here

MODEL_PATH=/app/models/churn_model.pkl
SCALER_PATH=/app/models/scaler.pkl
FEATURES_PATH=/app/models/feature_columns.pkl
ENCODING_MAPPINGS_PATH=/app/models/encoding_mappings.pkl
```

Start the application:

```bash
docker compose up -d --build
```

Check the containers:

```bash
docker compose ps
```

## Access

Frontend:

```text
http://localhost:8080
```

FastAPI Swagger:

```text
http://localhost:8000/docs
```

FastAPI ReDoc:

```text
http://localhost:8000/redoc
```

## Main API Operations

### Customers

```text
GET    /api/customers/
GET    /api/customers/{customer_id}
POST   /api/customers/
PUT    /api/customers/{customer_id}
DELETE /api/customers/{customer_id}
```

Customer data is managed through the FastAPI API.

### Predictions

```text
POST /api/predict
POST /api/predict/batch
GET  /api/predictions/recent
```

### Risk

```text
GET /api/customers/risk/high
```

The dashboard uses the prediction results to display High, Medium, and Low risk customers.

### Dashboard

```text
GET /api/dashboard/stats
GET /api/dashboard/summary
```

Dashboard statistics include:

* Total customers
* High-risk customers
* Medium-risk customers
* Low-risk customers
* Churn rate
* Average risk score
* Predictions performed today

### Model

```text
POST /api/model/retrain
GET  /api/model/info
```

## Prediction Example

```json
{
    "customer_id": "CUST-0005",
    "churn_probability": 0.72125,
    "churn_prediction": true,
    "risk_level": "High",
    "prediction_date": "2026-07-22T14:20:48.280824",
    "model_version": "v1.0"
}
```

## Model Artifacts

The trained model generates the following files:

```text
churn_model.pkl
scaler.pkl
feature_columns.pkl
encoding_mappings.pkl
metrics.pkl
```

These artifacts are loaded by the FastAPI backend during prediction.

## Database

The PostgreSQL database stores customer information and prediction history.

Customer records include information such as:

* Customer ID
* Demographic information
* Income
* Purchase behavior
* Subscription type
* Payment method
* Support activity
* Churn risk score
* Churn prediction
* Last prediction date

Prediction history stores:

* Customer ID
* Churn probability
* Prediction result
* Prediction date
* Model version

## Dashboard

The frontend dashboard provides:

* Customer statistics
* Risk classification
* Churn rate
* Average risk score
* Prediction count
* Risk distribution charts
* Customer risk tables
* Batch prediction
* Individual prediction
* Model information
* API documentation access

## Future Improvements

* Authentication and authorization
* Role-based access control
* Automated scheduled predictions
* Background task processing with Celery
* Redis integration
* MLflow model tracking
* Model version management
* Automated model retraining
* SHAP-based model explainability
* CI/CD pipeline
* Unit and integration tests
* Cloud deployment
* Model drift monitoring

## Project Goal

This project demonstrates an end-to-end AI backend architecture that integrates machine learning with a production-style REST API, relational database, Docker infrastructure, and web dashboard.

The main technologies are:

```text
Python
FastAPI
Machine Learning
PostgreSQL
Docker
JavaScript
```

## License

This project is intended for educational and portfolio purposes.
