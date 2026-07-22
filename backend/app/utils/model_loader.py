import os
import pickle
import logging
from typing import Any

logger = logging.getLogger(__name__)


class ModelLoader:
    def __init__(self):
        # Model dosyalarının yolları
        self.model_path = os.getenv(
            "MODEL_PATH",
            "/app/models/churn_model.pkl"
        )

        self.scaler_path = os.getenv(
            "SCALER_PATH",
            "/app/models/scaler.pkl"
        )

        self.features_path = os.getenv(
            "FEATURES_PATH",
            "/app/models/feature_columns.pkl"
        )

        self.encoding_mappings_path = os.getenv(
            "ENCODING_MAPPINGS_PATH",
            "/app/models/encoding_mappings.pkl"
        )

        # Cache
        self._model = None
        self._scaler = None
        self._features = None
        self._encoding_mappings = None

    def load_model(self) -> Any:
        """Load the trained machine learning model."""

        if self._model is None:
            try:
                if not os.path.exists(self.model_path):
                    raise FileNotFoundError(
                        f"Model file not found: {self.model_path}"
                    )

                with open(self.model_path, "rb") as f:
                    self._model = pickle.load(f)

                logger.info(
                    f"Model loaded successfully from "
                    f"{self.model_path}"
                )

            except Exception as e:
                logger.error(
                    f"Error loading model: {e}"
                )
                raise

        return self._model

    def load_scaler(self) -> Any:
        """Load the fitted StandardScaler."""

        if self._scaler is None:
            try:
                if not os.path.exists(self.scaler_path):
                    raise FileNotFoundError(
                        f"Scaler file not found: {self.scaler_path}"
                    )

                with open(self.scaler_path, "rb") as f:
                    self._scaler = pickle.load(f)

                logger.info(
                    f"Scaler loaded successfully from "
                    f"{self.scaler_path}"
                )

            except Exception as e:
                logger.error(
                    f"Error loading scaler: {e}"
                )
                raise

        return self._scaler

    def load_features(self) -> list:
        """Load the feature columns used during model training."""

        if self._features is None:
            try:
                if not os.path.exists(self.features_path):
                    raise FileNotFoundError(
                        f"Feature columns file not found: "
                        f"{self.features_path}"
                    )

                with open(self.features_path, "rb") as f:
                    self._features = pickle.load(f)

                logger.info(
                    f"Feature columns loaded successfully from "
                    f"{self.features_path}"
                )

            except Exception as e:
                logger.error(
                    f"Error loading feature columns: {e}"
                )
                raise

        return self._features

    def load_encoding_mappings(self) -> dict:
        """
        Load categorical encoding mappings.

        Example:
        {
            "gender": {
                "Female": 0,
                "Male": 1
            },
            "subscription_type": {
                "Basic": 0,
                "Enterprise": 1,
                "Premium": 2
            },
            "payment_method": {
                "Bank Transfer": 0,
                "Credit Card": 1,
                "PayPal": 2
            }
        }
        """

        if self._encoding_mappings is None:
            try:
                if not os.path.exists(
                    self.encoding_mappings_path
                ):
                    raise FileNotFoundError(
                        f"Encoding mappings file not found: "
                        f"{self.encoding_mappings_path}"
                    )

                with open(
                    self.encoding_mappings_path,
                    "rb"
                ) as f:
                    self._encoding_mappings = pickle.load(f)

                logger.info(
                    f"Encoding mappings loaded successfully from "
                    f"{self.encoding_mappings_path}"
                )

            except Exception as e:
                logger.error(
                    f"Error loading encoding mappings: {e}"
                )
                raise

        return self._encoding_mappings

    def save_model(
        self,
        model,
        scaler,
        features,
        encoding_mappings
    ):
        """
        Save model and all related artifacts.

        Saved files:
        - churn_model.pkl
        - scaler.pkl
        - feature_columns.pkl
        - encoding_mappings.pkl
        """

        # Create model directory if necessary
        model_directory = os.path.dirname(
            self.model_path
        )

        os.makedirs(
            model_directory,
            exist_ok=True
        )

        # Save model
        with open(
            self.model_path,
            "wb"
        ) as f:
            pickle.dump(
                model,
                f
            )

        # Save scaler
        with open(
            self.scaler_path,
            "wb"
        ) as f:
            pickle.dump(
                scaler,
                f
            )

        # Save feature columns
        with open(
            self.features_path,
            "wb"
        ) as f:
            pickle.dump(
                features,
                f
            )

        # Save encoding mappings
        with open(
            self.encoding_mappings_path,
            "wb"
        ) as f:
            pickle.dump(
                encoding_mappings,
                f
            )

        logger.info(
            "Model artifacts saved successfully:"
        )

        logger.info(
            f"Model: {self.model_path}"
        )

        logger.info(
            f"Scaler: {self.scaler_path}"
        )

        logger.info(
            f"Features: {self.features_path}"
        )

        logger.info(
            f"Encoding mappings: "
            f"{self.encoding_mappings_path}"
        )