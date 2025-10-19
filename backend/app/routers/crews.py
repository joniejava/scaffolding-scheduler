from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.db import SessionLocal
from app.models_crew import Crew

router = APIRouter(prefix="/crews", tags=["crews"])

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

class CrewIn(BaseModel):
    name: str
    home_postcode: str | None = None
    home_lat: float | None = None
    home_lng: float | None = None
    workday_start: str | None = None  # "07:00"
    workday_end: str | None = None    # "16:30"
    max_jobs_per_day: int | None = None

@router.post("", response_model=dict)
def create_crew(body: CrewIn, db: Session = Depends(get_db)):
    c = Crew(
        name=body.name,
        home_postcode=body.home_postcode,
        home_lat=body.home_lat, home_lng=body.home_lng,
        workday_start=body.workday_start, workday_end=body.workday_end,
        max_jobs_per_day=body.max_jobs_per_day,
    )
    db.add(c); db.commit(); db.refresh(c)
    return {"id": c.id, "name": c.name}

@router.get("", response_model=list[dict])
def list_crews(db: Session = Depends(get_db)):
    rows = db.query(Crew).order_by(Crew.id).all()
    return [
        {
            "id": r.id, "name": r.name,
            "home_postcode": r.home_postcode,
            "home_lat": r.home_lat, "home_lng": r.home_lng,
            "workday_start": r.workday_start, "workday_end": r.workday_end,
            "max_jobs_per_day": r.max_jobs_per_day,
        } for r in rows
    ]
from app.services.geocode import geocode_postcode_uk
from pydantic import BaseModel

class CrewGeocodePayload(BaseModel):
    postcode: str | None = None  # optional override

@router.post("/{crew_id}/geocode-home")
async def geocode_home(crew_id: int, body: CrewGeocodePayload | None = None, db: Session = Depends(get_db)):
    row = db.query(Crew).filter(Crew.id == crew_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="crew_not_found")
    postcode = (body.postcode if body else None) or row.home_postcode
    if not postcode:
        raise HTTPException(status_code=400, detail="missing_postcode")
    res = await geocode_postcode_uk(postcode)
    if "error" in res:
        raise HTTPException(status_code=404, detail=res)
    row.home_postcode = res["postcode_norm"]
    row.home_lat = res["lat"]
    row.home_lng = res["lng"]
    db.add(row); db.commit(); db.refresh(row)
    return {"id": row.id, "home_postcode": row.home_postcode, "home_lat": row.home_lat, "home_lng": row.home_lng}

