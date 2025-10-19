from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from datetime import datetime
import dateparser

from app.db import SessionLocal, engine
from app.models import Base, Job, JobPhase, PhaseType, PhaseStatus, Customer

router = APIRouter(tags=["scheduler"])

# DEV: ensure tables (until Alembic)
Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

def parse_uk(dt_str: str) -> datetime:
    dt = dateparser.parse(dt_str, settings={"DATE_ORDER":"DMY","TIMEZONE":"Europe/London","RETURN_AS_TIMEZONE_AWARE":False})
    if not dt: raise HTTPException(422, f"Invalid UK datetime: {dt_str}")
    return dt

@router.post("/jobs", status_code=201)
def create_job(payload: dict, db: Session = Depends(get_db)):
    title = payload.get("title")
    if not title: raise HTTPException(422, "title is required")
    job = Job(title=title, customer_name=payload.get("customer_name"), site_address=payload.get("site_address"))
    db.add(job); db.commit(); db.refresh(job)
    return job

@router.post("/jobs/{job_id}/phases", status_code=201)
def add_phase(job_id: int, payload: dict, db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if not job: raise HTTPException(404, "job not found")

    try:
        ptype = PhaseType(payload["type"])
    except Exception:
        raise HTTPException(422, "type must be ERECT or DISMANTLE")

    start_dt = parse_uk(payload.get("start"))
    end_dt = parse_uk(payload.get("end"))
    if end_dt <= start_dt: raise HTTPException(422, "end must be after start")

    crew = payload.get("crew_name")
    if crew:
        overlap = (db.query(JobPhase)
            .filter(JobPhase.crew_name==crew)
            .filter(JobPhase.start_dt < end_dt, JobPhase.end_dt > start_dt)
            .count())
        if overlap: raise HTTPException(409, f"Clash: crew {crew} already booked in that time window")

    phase = JobPhase(job_id=job.id, type=ptype, status=PhaseStatus.SCHEDULED,
                     start_dt=start_dt, end_dt=end_dt, crew_name=crew)
    db.add(phase); db.commit(); db.refresh(phase)
    return phase

@router.get("/phases")
def list_phases(from_dt: str | None = Query(None, description="DD/MM/YYYY HH:mm"),
                to_dt: str | None = Query(None, description="DD/MM/YYYY HH:mm"),
                db: Session = Depends(get_db)):
    q = db.query(JobPhase, Job).join(Job, Job.id == JobPhase.job_id)
    if from_dt: q = q.filter(JobPhase.end_dt >= parse_uk(from_dt))
    if to_dt:   q = q.filter(JobPhase.start_dt <= parse_uk(to_dt))

    rows = q.all()
    events = []
    for phase, job in rows:
        events.append({
            "id": f"phase-{phase.id}",
            "title": f"{phase.type} — {job.title} ({phase.crew_name or 'Unassigned'})",
            "start": phase.start_dt.isoformat(),
            "end": phase.end_dt.isoformat(),
            "resourceId": phase.crew_name or "unassigned",
        })
    return {"events": events}
