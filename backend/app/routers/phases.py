from __future__ import annotations

from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, Body, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_

from app.db import get_session
from app.models.core import Job, JobPhase, PhaseType, PhaseStatus

router = APIRouter(prefix="/phases", tags=["phases"])
jobs_router = APIRouter(prefix="/jobs", tags=["phases-by-job"])

def _iso(dt: datetime | None) -> Optional[str]:
    if dt is None:
        return None
    return dt.replace(microsecond=0).isoformat()

def _parse_dt(s: str) -> datetime:
    # "DD/MM/YYYY HH:MM"
    return datetime.strptime(s, "%d/%m/%Y %H:%M")

class PhaseIn(BaseModel):
    type: PhaseType = PhaseType.ERECT
    status: PhaseStatus = PhaseStatus.SCHEDULED
    start_dt: datetime | None = None
    end_dt: datetime | None = None
    crew_name: str | None = None

@router.get("")
async def list_phases(
    from_dt: str = Query(..., description='Format "DD/MM/YYYY HH:MM"'),
    to_dt: str = Query(..., description='Format "DD/MM/YYYY HH:MM"'),
    session: AsyncSession = Depends(get_session),
):
    start = _parse_dt(from_dt)
    end = _parse_dt(to_dt)

    q = select(JobPhase).where(
        and_(
            JobPhase.start_dt <= end,
            JobPhase.end_dt >= start,
        )
    )
    rows = (await session.execute(q)).scalars().all()
    return [
        {
            "id": r.id,
            "job_id": r.job_id,
            "type": r.type.value if hasattr(r.type, "value") else str(r.type),
            "status": r.status.value if hasattr(r.status, "value") else str(r.status),
            "start": _iso(r.start_dt),
            "end": _iso(r.end_dt),
            "crew_name": r.crew_name,
        }
        for r in rows
    ]

@jobs_router.post("/{job_id}/phases", status_code=201)
async def add_phase(
    job_id: int,
    payload: PhaseIn = Body(...),
    session: AsyncSession = Depends(get_session),
):
    job = await session.scalar(select(Job).where(Job.id == job_id))
    if not job:
        raise HTTPException(status_code=404, detail="job not found")

    start_dt = payload.start_dt or datetime.utcnow().replace(microsecond=0)
    end_dt = payload.end_dt or (start_dt + timedelta(hours=4))

    phase = JobPhase(
        job_id=job_id,
        type=payload.type,
        status=payload.status,
        start_dt=start_dt,
        end_dt=end_dt,
        crew_name=payload.crew_name,
    )
    session.add(phase)
    await session.commit()
    await session.refresh(phase)
    return {"id": phase.id}
