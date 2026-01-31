from sqlalchemy import Column, Integer, String, Date, Float
from app.config.database import Base

class LocalRate(Base):
    __tablename__ = "localrate"

    id = Column(Integer, primary_key=True, index=True)
    commodity = Column(String(100))
    variety = Column(String(100))
    grade = Column(String(50))
    arrival_date = Column(Date)
    local_price = Column(Float)

