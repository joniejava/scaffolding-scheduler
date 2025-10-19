import os, asyncio
from typing import List, Optional
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.db import SessionLocal
from app.services.planner import greedy_plan_for_crew

router = APIRouter(prefix="/routing", tags=["routing"])

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

def _env_int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, default))
    except Exception:
        return default

@router.get("/options")
def options():
    return {
        "provider": os.getenv("ROUTING_PROVIDER","osrm"),
        "osrm_base": os.getenv("OSRM_BASE","https://router.project-osrm.org"),
        "workday_start": os.getenv("WORKDAY_START","07:00"),
        "workday_end": os.getenv("WORKDAY_END","16:30"),
        "max_jobs_per_day": _env_int("MAX_JOBS_PER_DAY", 2),
    }

class PlanRequest(BaseModel):
    date: str
    crew_ids: Optional[List[int]] = None
    include_types: Optional[List[str]] = ["DISMANTLE","ERECT"]
    statuses: Optional[List[str]] = ["SCHEDULED","READY","UNASSIGNED"]

@router.post("/plan")
async def plan(req: PlanRequest, db: Session = Depends(get_db)):
    try:
        if req.crew_ids:
            crews = db.execute(text("""
               SELECT id, name, home_lat, home_lng, workday_start, workday_end, max_jobs_per_day
               FROM crews WHERE id = ANY(:ids)
            """), {"ids": req.crew_ids}).mappings().all()
        else:
            crews = db.execute(text("""
               SELECT id, name, home_lat, home_lng, workday_start, workday_end, max_jobs_per_day
               FROM crews ORDER BY id
            """)).mappings().all()

        phases = db.execute(text("""
           SELECT p.id, p.job_id, p.type, p.status, p.service_minutes,
                  j.lat, j.lng, COALESCE(p.priority::text, 'MED') AS priority
           FROM job_phases p
           JOIN jobs j ON j.id = p.job_id
           WHERE p.type = ANY(:types)
             AND (p.crew_id IS NULL)
             AND j.lat IS NOT NULL AND j.lng IS NOT NULL
        """), {"types": req.include_types}).mappings().all()

        tasks = [greedy_plan_for_crew(dict(c), [dict(p) for p in phases], req.date) for c in crews]
        plans = await asyncio.gather(*tasks)
        return {"date": req.date, "plans": plans}
    except Exception as e:
        # Return JSON instead of HTML 500
        return {"error": str(e), "hint": "Likely missing columns; run migrations below."}

class AcceptRequest(BaseModel):
    crew_id: int
    date: str
    stops: List[int]
    start_time: Optional[str] = None
@router.post("/accept")
def accept(req: AcceptRequest, db: Session = Depends(get_db)):
    from datetime import datetime, timedelta
    start_hm = req.start_time or os.getenv("WORKDAY_START","07:00")
    hh, mm = map(int, start_hm.split(":"))
    day = datetime.fromisoformat(req.date)
    cursor = day.replace(hour=hh, minute=mm, second=0, microsecond=0)
    rows = db.execute(text("SELECT id, service_minutes FROM job_phases WHERE id = ANY(:ids)"),
                      {"ids": req.stops}).mappings().all()
    svc = {r["id"]: (r["service_minutes"] or 60) for r in rows}
    for pid in req.stops:
        dur = int(svc.get(pid, 60))
        start_dt = cursor
        end_dt = cursor + timedelta(minutes=dur)
        db.execute(text("""
          UPDATE job_phases
          SET crew_id=:crew_id, start_dt=:start_dt, end_dt=:end_dt, status='SCHEDULED'
          WHERE id=:id
        """), {"crew_id": req.crew_id, "start_dt": start_dt, "end_dt": end_dt, "id": pid})
        cursor = end_dt
    db.commit()
    return {"ok": True, "assigned": len(req.stops)}
