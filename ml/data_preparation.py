import pandas as pd
import numpy as np
from sqlalchemy import create_engine
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ============================================================
# Load Data From Database
# ============================================================

def load_data_from_db(db_url):
    """Load customer data from PostgreSQL database."""

    engine = create_engine(db_url)

    query = """
        SELECT 
            customer_id,
            age,
            gender,
            income,
            tenure_months,
            total_purchases,
            avg_order_value,
            total_spent,
            days_since_last_purchase,
            active_days,
            support_tickets,
            support_resolution_hours,
            subscription_type,
            payment_method,
            is_active
        FROM customers
    """

    df = pd.read_sql(query, engine)

    logger.info(
        f"Loaded {len(df)} customers from database"
    )

    return df


# ============================================================
# Prepare Features
# ============================================================

def prepare_features(df):
    """
    Prepare customer data for model training.

    Returns:
        X:
            Prepared feature DataFrame

        y:
            Target variable (churn)

        feature_columns:
            List of feature names

        encoding_mappings:
            Category-to-integer mappings
    """

    # Work on a copy to avoid modifying original DataFrame
    df = df.copy()

    # --------------------------------------------------------
    # 1. Numeric Features
    # --------------------------------------------------------

    feature_columns = [
        "tenure_months",
        "total_purchases",
        "avg_order_value",
        "total_spent",
        "days_since_last_purchase",
        "active_days",
        "support_tickets",
        "support_resolution_hours",
        "age",
        "income",
    ]

    # Handle missing numeric values
    df[feature_columns] = (
        df[feature_columns]
        .fillna(0)
    )

    # --------------------------------------------------------
    # 2. Create Target Variable
    # --------------------------------------------------------

    # Active customer  -> churn = 0
    # Inactive customer -> churn = 1

    df["churn"] = (
        ~df["is_active"]
    ).astype(int)

    # --------------------------------------------------------
    # 3. Create Encoding Mappings
    # --------------------------------------------------------

    encoding_mappings = {}

    # ========================================================
    # Gender Encoding
    # ========================================================

    if "gender" in df.columns:

        categories = sorted(
            df["gender"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        gender_mapping = {
            category: index
            for index, category
            in enumerate(categories)
        }

        df["gender_encoded"] = (
            df["gender"]
            .astype(str)
            .map(gender_mapping)
            .fillna(-1)
            .astype(int)
        )

        encoding_mappings["gender"] = (
            gender_mapping
        )

        feature_columns.append(
            "gender_encoded"
        )

        logger.info(
            f"Gender mapping: "
            f"{gender_mapping}"
        )

    # ========================================================
    # Subscription Type Encoding
    # ========================================================

    if "subscription_type" in df.columns:

        categories = sorted(
            df["subscription_type"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        subscription_mapping = {
            category: index
            for index, category
            in enumerate(categories)
        }

        df["subscription_type_encoded"] = (
            df["subscription_type"]
            .astype(str)
            .map(subscription_mapping)
            .fillna(-1)
            .astype(int)
        )

        encoding_mappings[
            "subscription_type"
        ] = subscription_mapping

        feature_columns.append(
            "subscription_type_encoded"
        )

        logger.info(
            f"Subscription mapping: "
            f"{subscription_mapping}"
        )

    # ========================================================
    # Payment Method Encoding
    # ========================================================

    if "payment_method" in df.columns:

        categories = sorted(
            df["payment_method"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        payment_mapping = {
            category: index
            for index, category
            in enumerate(categories)
        }

        df["payment_method_encoded"] = (
            df["payment_method"]
            .astype(str)
            .map(payment_mapping)
            .fillna(-1)
            .astype(int)
        )

        encoding_mappings[
            "payment_method"
        ] = payment_mapping

        feature_columns.append(
            "payment_method_encoded"
        )

        logger.info(
            f"Payment mapping: "
            f"{payment_mapping}"
        )

    # --------------------------------------------------------
    # 4. Prepare Final Feature Matrix
    # --------------------------------------------------------

    X = df[
        feature_columns
    ].copy()

    # --------------------------------------------------------
    # 5. Prepare Target
    # --------------------------------------------------------

    y = df[
        "churn"
    ].copy()

    # --------------------------------------------------------
    # 6. Logging
    # --------------------------------------------------------

    logger.info(
        f"Prepared {len(X)} samples "
        f"with {len(feature_columns)} features"
    )

    logger.info(
        f"Feature columns: "
        f"{feature_columns}"
    )

    logger.info(
        f"Encoding mappings: "
        f"{encoding_mappings}"
    )

    # --------------------------------------------------------
    # 7. Return
    # --------------------------------------------------------

    return (
        X,
        y,
        feature_columns,
        encoding_mappings,
    )


# ============================================================
# Generate Synthetic Sample Data
# ============================================================

def generate_sample_data(
    num_samples=1000
):
    """
    Generate synthetic customer data
    for testing and model training.
    """

    np.random.seed(42)

    data = {

        "customer_id": [
            f"CUST-{i:04d}"
            for i in range(num_samples)
        ],

        "age": np.random.randint(
            18,
            70,
            num_samples
        ),

        "gender": np.random.choice(
            [
                "Male",
                "Female"
            ],
            num_samples
        ),

        "income": np.random.uniform(
            20000,
            120000,
            num_samples
        ),

        "tenure_months": np.random.randint(
            1,
            60,
            num_samples
        ),

        "total_purchases": np.random.randint(
            1,
            100,
            num_samples
        ),

        "avg_order_value": np.random.uniform(
            10,
            500,
            num_samples
        ),

        "total_spent": np.random.uniform(
            100,
            10000,
            num_samples
        ),

        "days_since_last_purchase": np.random.randint(
            1,
            365,
            num_samples
        ),

        "active_days": np.random.randint(
            1,
            180,
            num_samples
        ),

        "support_tickets": np.random.randint(
            0,
            10,
            num_samples
        ),

        "support_resolution_hours": np.random.randint(
            1,
            72,
            num_samples
        ),

        "subscription_type": np.random.choice(
            [
                "Basic",
                "Premium",
                "Enterprise",
            ],
            num_samples
        ),

        "payment_method": np.random.choice(
            [
                "Credit Card",
                "PayPal",
                "Bank Transfer",
            ],
            num_samples
        ),

        "is_active": np.random.choice(
            [
                True,
                False,
            ],
            num_samples,
            p=[
                0.85,
                0.15,
            ],
        ),
    }

    df = pd.DataFrame(
        data
    )

    logger.info(
        f"Generated "
        f"{len(df)} sample records"
    )

    return df