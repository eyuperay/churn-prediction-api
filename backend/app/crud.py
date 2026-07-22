from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from app import models, schemas
from datetime import datetime, timedelta


def get_customer(db: Session, customer_id: str):
    """
    Get a single customer by customer_id.
    """
    return (
        db.query(models.Customer)
        .filter(models.Customer.customer_id == customer_id)
        .first()
    )


def get_customers(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    is_active: bool = None
):
    """
    Get customers with optional active/inactive filtering.
    """

    query = db.query(models.Customer)

    if is_active is not None:
        query = query.filter(
            models.Customer.is_active == is_active
        )

    return (
        query
        .offset(skip)
        .limit(limit)
        .all()
    )


def create_customer(
    db: Session,
    customer: schemas.CustomerCreate
):
    """
    Create a new customer.
    """

    db_customer = models.Customer(
        **customer.dict()
    )

    db.add(db_customer)
    db.commit()
    db.refresh(db_customer)

    return db_customer


def update_customer(
    db: Session,
    customer_id: str,
    customer_update: schemas.CustomerUpdate
):
    """
    Update an existing customer.
    """

    db_customer = get_customer(
        db,
        customer_id
    )

    if db_customer:

        update_data = customer_update.dict(
            exclude_unset=True
        )

        for key, value in update_data.items():
            setattr(
                db_customer,
                key,
                value
            )

        db.commit()
        db.refresh(db_customer)

    return db_customer


def update_churn_prediction(
    db: Session,
    customer_id: str,
    churn_probability: float,
    churn_prediction: bool
):
    """
    Update churn prediction results for a customer.
    """

    db_customer = get_customer(
        db,
        customer_id
    )

    if db_customer:

        db_customer.churn_risk_score = (
            churn_probability * 100
        )

        db_customer.churn_prediction = (
            churn_prediction
        )

        db_customer.last_prediction_date = (
            datetime.now()
        )

        db.commit()
        db.refresh(db_customer)

    return db_customer


def log_prediction(
    db: Session,
    customer_id: str,
    churn_probability: float,
    churn_prediction: bool,
    model_version: str
):
    """
    Save a prediction record to prediction_logs.
    """

    db_log = models.PredictionLog(
        customer_id=customer_id,
        churn_probability=churn_probability,
        churn_prediction=churn_prediction,
        model_version=model_version
    )

    db.add(db_log)
    db.commit()
    db.refresh(db_log)

    return db_log


def get_high_risk_customers(
    db: Session,
    threshold: float = 0.7
):
    """
    Get customers with high churn risk.

    threshold:
        0.7 = 70% risk
    """

    return (
        db.query(models.Customer)
        .filter(
            models.Customer.churn_risk_score
            >= threshold * 100
        )
        .order_by(
            desc(
                models.Customer.churn_risk_score
            )
        )
        .all()
    )


def get_dashboard_stats(db: Session):
    """
    Calculate dashboard statistics.

    Statistics include:

    - Total customers
    - High-risk customers
    - Medium-risk customers
    - Low-risk customers
    - Churn rate
    - Average risk score
    - Customers at risk
    - Predictions made today
    """

    # ---------------------------------------------------------
    # 1. TOTAL CUSTOMERS
    # ---------------------------------------------------------
    # Burada artık sadece is_active=True müşteriler sayılmıyor.
    # Aktif ve pasif tüm müşteriler dahil ediliyor.

    total_customers = (
        db.query(
            func.count(
                models.Customer.id
            )
        )
        .scalar()
        or 0
    )


    # ---------------------------------------------------------
    # 2. HIGH RISK CUSTOMERS
    # ---------------------------------------------------------
    # Risk score >= 70

    high_risk = (
        db.query(
            func.count(
                models.Customer.id
            )
        )
        .filter(
            models.Customer.churn_risk_score >= 70
        )
        .scalar()
        or 0
    )


    # ---------------------------------------------------------
    # 3. MEDIUM RISK CUSTOMERS
    # ---------------------------------------------------------
    # Risk score 40 ile 69.99 arasında

    medium_risk = (
        db.query(
            func.count(
                models.Customer.id
            )
        )
        .filter(
            models.Customer.churn_risk_score >= 40,
            models.Customer.churn_risk_score < 70
        )
        .scalar()
        or 0
    )


    # ---------------------------------------------------------
    # 4. LOW RISK CUSTOMERS
    # ---------------------------------------------------------
    # Risk score < 40
    #
    # Ancak henüz tahmin yapılmamış müşterilerde
    # churn_risk_score NULL olabilir.
    #
    # NULL değerleri düşük risk olarak saymıyoruz.
    # Böylece henüz tahmin yapılmamış müşteriler
    # yanlışlıkla Low Risk kategorisine girmiyor.

    low_risk = (
        db.query(
            func.count(
                models.Customer.id
            )
        )
        .filter(
            models.Customer.churn_risk_score.isnot(None),
            models.Customer.churn_risk_score < 40
        )
        .scalar()
        or 0
    )


    # ---------------------------------------------------------
    # 5. CHURN RATE
    # ---------------------------------------------------------
    # Churn olmuş müşteriler:
    #
    # is_active = False
    #
    # Churn Rate:
    #
    # churned_customers / total_customers * 100

    churned_customers = (
        db.query(
            func.count(
                models.Customer.id
            )
        )
        .filter(
            models.Customer.is_active == False
        )
        .scalar()
        or 0
    )

    churn_rate = (
        churned_customers
        / total_customers
        * 100
        if total_customers > 0
        else 0
    )


    # ---------------------------------------------------------
    # 6. AVERAGE RISK SCORE
    # ---------------------------------------------------------
    # Sadece tahmin yapılmış müşteriler dahil edilir.
    #
    # NULL risk skorları ortalamaya dahil edilmez.

    avg_risk = (
        db.query(
            func.avg(
                models.Customer.churn_risk_score
            )
        )
        .filter(
            models.Customer.churn_risk_score.isnot(None)
        )
        .scalar()
        or 0
    )


    # ---------------------------------------------------------
    # 7. CUSTOMERS AT RISK
    # ---------------------------------------------------------
    # Yüksek riskli müşterileri getiriyoruz.
    #
    # Artık is_active=True filtresi yok.
    # Çünkü churn olmuş veya pasif müşteriler de
    # risk listesinde görülebilmeli.

    at_risk = (
        get_high_risk_customers(
            db,
            threshold=0.7
        )
    )

    # Dashboard'da en fazla 10 müşteri göster.

    at_risk = at_risk[:10]


    # ---------------------------------------------------------
    # 8. PREDICTIONS TODAY
    # ---------------------------------------------------------
    # Bugün yapılan tahminlerin sayısı.

    today_start = datetime.now().replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0
    )

    predictions_today = (
        db.query(
            func.count(
                models.PredictionLog.id
            )
        )
        .filter(
            models.PredictionLog.prediction_date
            >= today_start
        )
        .scalar()
        or 0
    )


    # ---------------------------------------------------------
    # 9. RETURN DASHBOARD DATA
    # ---------------------------------------------------------

    return {
        "total_customers": total_customers,
        "high_risk_customers": high_risk,
        "medium_risk_customers": medium_risk,
        "low_risk_customers": low_risk,
        "churn_rate": round(
            churn_rate,
            2
        ),
        "average_risk_score": round(
            float(avg_risk),
            2
        ),
        "customers_at_risk": at_risk,
        "predictions_today": predictions_today
    }