from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.db import SessionLocal
from app.services.geocode import geocode_postcode_uk

router = APIRouter(prefix="/geo", tags=["geo"])

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

class PostcodePayload(BaseModel):
    postcode: str

@router.post("/geocode-postcode")
async def geocode_postcode(body: PostcodePayload):
    res = await geocode_postcode_uk(body.postcode)
    if "error" in res:
        raise HTTPException(status_code=404, detail=res)
    return res

class JobGeocodePayload(BaseModel):
    postcode: str | None = None   # optional override

@router.post("/jobs/{job_id}/geocode")
async def geocode_job(job_id: int, body: JobGeocodePayload | None = None, db: Session = Depends(get_db)):
    # fetch current job
    row = db.execute(text("SELECT id, postcode FROM jobs WHERE id=:id"), {"id": job_id}).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="job_not_found")
    postcode = (body.postcode if body else None) or row["postcode"]
    if not postcode:
        raise HTTPException(status_code=400, detail="missing_postcode")

    res = await geocode_postcode_uk(postcode)
    if "error" in res:
        raise HTTPException(status_code=404, detail=res)

    db.execute(text("""
        UPDATE jobs SET postcode=:pc, lat=:lat, lng=:lng WHERE id=:id
    """), {"pc": res["postcode_norm"], "lat": res["lat"], "lng": res["lng"], "id": job_id})
    db.commit()
    return {"id": job_id, "postcode": res["postcode_norm"], "lat": res["lat"], "lng": res["lng"]}
