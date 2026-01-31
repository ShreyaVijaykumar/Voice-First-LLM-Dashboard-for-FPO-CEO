# app/routes/commodity_routes.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.config.database import SessionLocal
from app.models.local_rate import LocalRate

router = APIRouter(prefix="/commodities", tags=["Commodities"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/list")
def get_commodities(db: Session = Depends(get_db)):
    commodities = db.query(LocalRate.commodity).distinct().all()
    return [c[0] for c in commodities]
