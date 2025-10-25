# backend/app/routers/map.py
from __future__ import annotations

from datetime import datetime, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.models.core import Job  # adjust import if your models live elsewhere
from app.models.core import JobPhase  # same note as above

router = APIRouter(prefix="/map/markers", tags=["map"])

# Macclesfield (SK10) approx
BASE_LAT = 53.26
BASE_LNG = -2.125

@router.get("/ping")
async def ping():
    return {"ok": True}

@router.get("")
async def markers(
    session: AsyncSession = Depends(get_session),
    # optional window (defaults to “today”)
    from_dt: Optional[str] = Query(None, description="DD/MM/YYYY HH:MM"),
    to_dt: Optional[str] = Query(None, description="DD/MM/YYYY HH:MM"),
):
    # figure time window (local-ish naive times)
    def parse(dt: Optional[str]) -> Optional[datetime]:
        if not dt:
            return None
        # expects DD/MM/YYYY HH:MM
        return datetime.strptime(dt, "%d/%m/%Y %H:%M")

    start = parse(from_dt)
    end = parse(to_dt)

    if start is None or end is None:
        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        start = today
        end = today + timedelta(days=1) - timedelta(seconds=1)

    # select phases + job data
    stmt = (
        select(
            JobPhase.id,
            JobPhase.job_id,
            JobPhase.type,
            JobPhase.status,
            JobPhase.start_dt,
            JobPhase.end_dt,
            Job.title,
            Job.customer_name,
            Job.site_address,
        )
        .join(Job, Job.id == JobPhase.job_id)
        .where(JobPhase.start_dt <= end)
        .order_by(JobPhase.start_dt.asc())
    )

    rows = (await session.execute(stmt)).all()

    # If you don’t have real geocoding yet, we place points deterministically
    # near SK10 so multiple jobs spread out and are clickable.
    def jitter(job_id: int) -> tuple[float, float]:
        # small “ring” spread based on id
        lat = BASE_LAT + ((job_id % 40) - 20) * 0.001
        lng = BASE_LNG + ((job_id % 40) - 20) * 0.001
        return lat, lng

    out: List[dict] = []
    for r in rows:
        phase_id, job_id, ptype, pstatus, pstart, pend, title, customer, address = r
        lat, lng = jitter(job_id)
        out.append(
            {
                "phase_id": phase_id,
                "job_id": job_id,
                "title": title or "Job",
                "address": address or "",
                "status": str(pstatus) if pstatus is not None else None,
                "type": str(ptype) if ptype is not None else None,
                "start": pstart.isoformat() if pstart else None,
                "end": pend.isoformat() if pend else None,
                "customer_name": customer or "",
                "lat": lat,
                "lng": lng,
            }
        )
    return out

