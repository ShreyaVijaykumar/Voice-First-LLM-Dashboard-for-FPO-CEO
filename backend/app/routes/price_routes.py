from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.config.database import SessionLocal
from app.repositories.price_repo import get_last_5_days_prices
from app.services.govt_api import fetch_govt_price
from app.services.price_service import enrich_price_records

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/prices/last-5-days")
def last_5_days_prices(
    vegetable: str,
    state: str,
    district: str,
    api_key: str,
    db: Session = Depends(get_db)
):
    # 1️⃣ Local DB data
    last_5_days = get_last_5_days_prices(db, vegetable)

    # 2️⃣ Govt API (50kg)
    govt_data = fetch_govt_price(
        commodity=vegetable,
        state=state,
        district=district,
        api_key=api_key
    )

    govt_price_50kg = (
        float(govt_data["modal_price"])
        if govt_data and govt_data.get("modal_price")
        else None
    )

    # 3️⃣ Attach govt price to EACH record
    for record in last_5_days:
        record["govt_price"] = govt_price_50kg

    # 4️⃣ Convert to per-kg + calculate profit/loss
    enriched = enrich_price_records(last_5_days)

    return enriched
