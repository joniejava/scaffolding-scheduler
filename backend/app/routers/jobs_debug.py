from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.db import SessionLocal

router = APIRouter(prefix="/debug", tags=["debug"])

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

@router.get("/jobs")
def list_jobs(db: Session = Depends(get_db)):
    rows = db.execute(text("SELECT id, title, COALESCE(postcode,'') AS postcode, lat, lng FROM jobs ORDER BY id LIMIT 10")).mappings().all()
    return [dict(r) for r in rows]
