from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.db import get_session
from app.models.core import Job, JobPhase

router = APIRouter(prefix="/map", tags=["map"])

@router.get("/markers")
async def markers(session: AsyncSession = Depends(get_session)):
    # jobs with lat/lng set
    jobs = (await session.execute(
        select(
            Job.id, Job.title, Job.site_address, Job.lat, Job.lng,
            func.coalesce(func.min(JobPhase.start_dt), None).label("first_start"),
            func.count(JobPhase.id).label("phase_count"),
        )
        .join(JobPhase, JobPhase.job_id == Job.id, isouter=True)
        .where(Job.lat.is_not(None), Job.lng.is_not(None))
        .group_by(Job.id)
    )).all()

    return [
        {
            "job_id": j.id,
            "title": j.title,
            "address": j.site_address,
            "lat": float(j.lat),
            "lng": float(j.lng),
            "first_start": j.first_start,
            "phase_count": int(j.phase_count or 0),
        }
        for j in jobs
    ]
