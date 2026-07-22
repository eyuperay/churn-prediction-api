from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import pandas as pd
from datetime import datetime

from app import crud, schemas
from app.database import get_db
from app.utils.model_loader import ModelLoader


router = APIRouter()


def prepare_prediction_features(
    request,
    features,
    encoding_mappings
):
    """
    Prepare raw customer data for model prediction.

    Uses the exact category mappings created during model training.
    """

    # Convert Pydantic request to dictionary
    feature_dict = request.model_dump()

    # Create DataFrame
    feature_df = pd.DataFrame([feature_dict])

    # Encode gender
    if "gender" in encoding_mappings:
        gender_mapping = encoding_mappings["gender"]

        feature_df["gender_encoded"] = (
            feature_df["gender"]
            .map(gender_mapping)
            .fillna(-1)
            .astype(int)
        )

    # Encode subscription type
    if "subscription_type" in encoding_mappings:
        subscription_mapping = encoding_mappings[
            "subscription_type"
        ]

        feature_df["subscription_type_encoded"] = (
            feature_df["subscription_type"]
            .map(subscription_mapping)
            .fillna(-1)
            .astype(int)
        )

    # Encode payment method
    if "payment_method" in encoding_mappings:
        payment_mapping = encoding_mappings[
            "payment_method"
        ]

        feature_df["payment_method_encoded"] = (
            feature_df["payment_method"]
            .map(payment_mapping)
            .fillna(-1)
            .astype(int)
        )

    # Select features in exact training order
    feature_df = feature_df[features]

    return feature_df


@router.post(
    "/",
    response_model=schemas.PredictionResponse
)
def predict_churn(
    request: schemas.PredictionRequest,
    db: Session = Depends(get_db)
):
    """Predict churn for a single customer."""

    try:

        # Load trained model
        model_loader = ModelLoader()

        model = model_loader.load_model()
        scaler = model_loader.load_scaler()
        features = model_loader.load_features()

        # Load category encoding mappings
        encoding_mappings = (
            model_loader.load_encoding_mappings()
        )

        # Prepare prediction features
        feature_df = prepare_prediction_features(
            request,
            features,
            encoding_mappings
        )

        # Scale features
        scaled_features = scaler.transform(
            feature_df
        )

        # Make prediction
        probability = model.predict_proba(
            scaled_features
        )[0][1]

        prediction = model.predict(
            scaled_features
        )[0]

        # Determine risk level
        if probability >= 0.7:
            risk_level = "High"

        elif probability >= 0.4:
            risk_level = "Medium"

        else:
            risk_level = "Low"

        # Save prediction to database
        if request.customer_id:

            crud.update_churn_prediction(
                db,
                request.customer_id,
                float(probability),
                bool(prediction)
            )

            crud.log_prediction(
                db,
                request.customer_id,
                float(probability),
                bool(prediction),
                "v1.0"
            )

        return schemas.PredictionResponse(
            customer_id=request.customer_id,
            churn_probability=float(probability),
            churn_prediction=bool(prediction),
            risk_level=risk_level,
            prediction_date=datetime.now(),
            model_version="v1.0"
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Prediction error: {str(e)}"
        )


@router.post(
    "/batch",
    response_model=List[schemas.PredictionResponse]
)
def predict_churn_batch(
    request: schemas.BatchPredictionRequest,
    db: Session = Depends(get_db)
):
    """Predict churn for multiple customers."""

    try:

        results = []

        for customer in request.customers:

            prediction = predict_churn(
                customer,
                db
            )

            results.append(prediction)

        return results

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Batch prediction error: {str(e)}"
        )


@router.get("/model/info")
def get_model_info():
    """Get model information and statistics."""

    try:

        model_loader = ModelLoader()

        model = model_loader.load_model()
        features = model_loader.load_features()

        # Load category encoding mappings
        encoding_mappings = (
            model_loader.load_encoding_mappings()
        )

        # Get feature importance
        if hasattr(
            model,
            "feature_importances_"
        ):

            importance = dict(
                zip(
                    features,
                    model.feature_importances_.tolist()
                )
            )

        else:

            importance = {}

        return {
            "model_version": "v1.0",
            "features": features,
            "feature_importance": importance,
            "encoding_mappings": encoding_mappings,
            "last_training_date": datetime.now().isoformat()
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Model info error: {str(e)}"
        )