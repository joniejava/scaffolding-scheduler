from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.db import SessionLocal
from app import models
from app.schemas import CustomerIn, CustomerOut

router = APIRouter(prefix="/customers", tags=["customers"])

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

@router.get("", response_model=List[CustomerOut])
def list_customers(db: Session = Depends(get_db)):
    return db.query(models.Customer).order_by(models.Customer.created_at.desc()).all()

@router.post("", response_model=CustomerOut, status_code=201)
def create_customer(payload: CustomerIn, db: Session = Depends(get_db)):
    c = models.Customer(**payload.model_dump())
    db.add(c); db.commit(); db.refresh(c)
    return c
