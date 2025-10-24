from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from datetime import datetime, timedelta
from app.db import get_session
from app.models.core import Job, JobPhase, PhaseType, PhaseStatus

router = APIRouter(prefix="/phases", tags=["agenda"])

def _row(p: JobPhase, j: Job):
    tv = lambda x: x.value if hasattr(x, "value") else str(x)
    return {
        "phase_id": p.id,
        "job_id": j.id,
        "job_title": j.title,
        "address": j.site_address,
        "type": tv(p.type),
        "status": tv(p.status),
        "start": p.start_dt,
        "end": p.end_dt,
        "crew_name": p.crew_name,
    }

@router.get("/agenda")
async def agenda(session: AsyncSession = Depends(get_session)):
    # TIMESTAMP WITHOUT TIME ZONE in DB -> compare with naive UTC
    now = datetime.utcnow()
    in_7 = now + timedelta(days=7)

    q_up = (
        select(JobPhase, Job)
        .join(Job, Job.id == JobPhase.job_id)
        .where(
            and_(
                JobPhase.type == PhaseType.ERECT,
                JobPhase.status != PhaseStatus.UP,
                JobPhase.start_dt <= in_7,
            )
        )
        .order_by(JobPhase.start_dt.asc())
    )
    up_rows = (await session.execute(q_up)).all()

    q_down = (
        select(JobPhase, Job)
        .join(Job, Job.id == JobPhase.job_id)
        .where(
            and_(
                JobPhase.type == PhaseType.DISMANTLE,
                JobPhase.status != PhaseStatus.DOWN,
                JobPhase.start_dt <= in_7,
            )
        )
        .order_by(JobPhase.start_dt.asc())
    )
    down_rows = (await session.execute(q_down)).all()

    return {
        "waiting_up": [_row(p, j) for (p, j) in up_rows],
        "waiting_down": [_row(p, j) for (p, j) in down_rows],
    }
