from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.config.database import SessionLocal
from app.models.local_rate import LocalRate
from app.services.govt_api import fetch_govt_price
from app.services.comparison import compare_prices

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/compare-price")
def compare_price(
    commodity: str,
    state: str,
    district: str,
    api_key: str,
    db: Session = Depends(get_db)
):
    local = (
        db.query(LocalRate)
        .filter(LocalRate.commodity == commodity)
        .order_by(LocalRate.arrival_date.desc())
        .first()
    )

    if not local:
        raise HTTPException(status_code=404, detail="Local price not found")

    govt = fetch_govt_price(commodity, state, district, api_key)

    if not govt:
        raise HTTPException(status_code=502, detail="Govt price API unavailable")

    comparison = compare_prices(local.local_price, float(govt["modal_price"]))

    return {
        "commodity": commodity,
        "local_price": local.local_price,
        "govt_price": govt["modal_price"],
        "comparison": comparison
    }
