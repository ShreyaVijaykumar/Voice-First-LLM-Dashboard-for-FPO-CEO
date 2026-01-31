from sqlalchemy.orm import Session
from app.models.local_rate import LocalRate


def get_last_5_days_prices(db: Session, commodity: str):
    rows = (
        db.query(LocalRate)
        .filter(LocalRate.commodity == commodity)
        .order_by(LocalRate.arrival_date.desc())
        .limit(5)
        .all()
    )

    return [
        {
            "date": r.arrival_date.strftime("%d/%m/%Y"),
            "local_price": r.local_price,
            "govt_price": None  # will be filled later
        }
        for r in rows
    ]
