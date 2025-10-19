from sqlalchemy import Column, Integer, String, Float
from app.db import Base  # assumes you already have Base in app.db

class Crew(Base):
    __tablename__ = "crews"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    home_postcode = Column(String(16), nullable=True)
    home_lat = Column(Float, nullable=True)
    home_lng = Column(Float, nullable=True)
    workday_start = Column(String(5), nullable=True)   # "07:00"
    workday_end = Column(String(5), nullable=True)     # "16:30"
    max_jobs_per_day = Column(Integer, nullable=True)  # default 2
