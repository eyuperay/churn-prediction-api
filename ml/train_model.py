import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    classification_report,
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
)
import pickle
import os
from dotenv import load_dotenv
import logging
from datetime import datetime

from data_preparation import (
    load_data_from_db,
    prepare_features,
    generate_sample_data,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def train_model():
    """Train the churn prediction model"""

    load_dotenv()

    # ---------------------------------------------------------
    # 1. Load data
    # ---------------------------------------------------------
    db_url = os.getenv("DATABASE_URL")

    if db_url:
        db_df = load_data_from_db(db_url)

        if db_df.shape[0] > 0:
            df = db_df
            logger.info("Using data from database")
        else:
            df = generate_sample_data(2000)
            logger.info("Database is empty. Using generated sample data")
    else:
        df = generate_sample_data(2000)
        logger.info("DATABASE_URL not found. Using generated sample data")

    # ---------------------------------------------------------
    # 2. Prepare features
    # ---------------------------------------------------------
    X, y, feature_columns, encoding_mappings = prepare_features(df)

    logger.info(
        f"Prepared {len(X)} samples with "
        f"{len(feature_columns)} features"
    )

    logger.info(f"Feature columns: {feature_columns}")

    # ---------------------------------------------------------
    # 3. Split data
    # ---------------------------------------------------------
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y,
    )

    # ---------------------------------------------------------
    # 4. Scale features
    # ---------------------------------------------------------
    scaler = StandardScaler()

    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # ---------------------------------------------------------
    # 5. Train model
    # ---------------------------------------------------------
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1,
    )

    model.fit(X_train_scaled, y_train)

    # ---------------------------------------------------------
    # 6. Evaluate model
    # ---------------------------------------------------------
    y_pred = model.predict(X_test_scaled)
    y_pred_proba = model.predict_proba(X_test_scaled)[:, 1]

    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(
        y_test,
        y_pred,
        zero_division=0,
    )
    recall = recall_score(
        y_test,
        y_pred,
        zero_division=0,
    )
    f1 = f1_score(
        y_test,
        y_pred,
        zero_division=0,
    )

    logger.info("Model Performance:")
    logger.info(f"  Accuracy: {accuracy:.4f}")
    logger.info(f"  Precision: {precision:.4f}")
    logger.info(f"  Recall: {recall:.4f}")
    logger.info(f"  F1 Score: {f1:.4f}")

    logger.info("\nClassification Report:")
    logger.info(
        classification_report(
            y_test,
            y_pred,
            zero_division=0,
        )
    )

    # ---------------------------------------------------------
    # 7. Cross-validation
    # ---------------------------------------------------------
    cv_scores = cross_val_score(
        model,
        X_train_scaled,
        y_train,
        cv=5,
    )

    logger.info(
        f"Cross-validation scores: {cv_scores}"
    )

    logger.info(
        f"Mean CV score: "
        f"{cv_scores.mean():.4f} "
        f"(+/- {cv_scores.std() * 2:.4f})"
    )

    # ---------------------------------------------------------
    # 8. Feature importance
    # ---------------------------------------------------------
    feature_importance = dict(
        zip(
            feature_columns,
            model.feature_importances_,
        )
    )

    sorted_importance = sorted(
        feature_importance.items(),
        key=lambda x: x[1],
        reverse=True,
    )

    logger.info("\nFeature Importance:")

    for feature, importance in sorted_importance:
        logger.info(
            f"  {feature}: {importance:.4f}"
        )

    # ---------------------------------------------------------
    # 9. Model paths
    # ---------------------------------------------------------
    model_path = os.getenv(
        "MODEL_PATH",
        "/app/models/churn_model.pkl",
    )

    scaler_path = os.getenv(
        "SCALER_PATH",
        "/app/models/scaler.pkl",
    )

    features_path = os.getenv(
        "FEATURES_PATH",
        "/app/models/feature_columns.pkl",
    )

    encoding_mappings_path = os.getenv(
        "ENCODING_MAPPINGS_PATH",
        "/app/models/encoding_mappings.pkl",
    )

    metrics_path = "/app/models/metrics.pkl"

    # Ensure directory exists
    os.makedirs(
        os.path.dirname(model_path),
        exist_ok=True,
    )

    # ---------------------------------------------------------
    # 10. Save model
    # ---------------------------------------------------------
    with open(model_path, "wb") as f:
        pickle.dump(model, f)

    # ---------------------------------------------------------
    # 11. Save scaler
    # ---------------------------------------------------------
    with open(scaler_path, "wb") as f:
        pickle.dump(scaler, f)

    # ---------------------------------------------------------
    # 12. Save feature columns
    # ---------------------------------------------------------
    with open(features_path, "wb") as f:
        pickle.dump(feature_columns, f)

    # ---------------------------------------------------------
    # 13. Save encoding mappings
    # ---------------------------------------------------------
    with open(
        encoding_mappings_path,
        "wb",
    ) as f:
        pickle.dump(
            encoding_mappings,
            f,
        )

    # ---------------------------------------------------------
    # 14. Save metrics
    # ---------------------------------------------------------
    metrics = {
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1_score": f1,
        "cv_mean": cv_scores.mean(),
        "cv_std": cv_scores.std(),
        "feature_importance": sorted_importance,
        "training_date": datetime.now().isoformat(),
    }

    with open(
        metrics_path,
        "wb",
    ) as f:
        pickle.dump(
            metrics,
            f,
        )

    # ---------------------------------------------------------
    # 15. Log saved files
    # ---------------------------------------------------------
    logger.info(
        f"Model saved to {model_path}"
    )

    logger.info(
        f"Scaler saved to {scaler_path}"
    )

    logger.info(
        f"Features saved to {features_path}"
    )

    logger.info(
        f"Encoding mappings saved to "
        f"{encoding_mappings_path}"
    )

    logger.info(
        f"Metrics saved to {metrics_path}"
    )

    logger.info(
        "Training completed successfully!"
    )

    return (
        model,
        scaler,
        feature_columns,
        encoding_mappings,
    )


if __name__ == "__main__":
    train_model()