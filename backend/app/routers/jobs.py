from __future__ import annotations

from fastapi import APIRouter, Depends, Body
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db import get_session
from app.models.core import Job

router = APIRouter(prefix="/jobs", tags=["jobs"])


# ----- Pydantic models -----
class JobIn(BaseModel):
    title: str = "High St."
    customer_name: str | None = "Acme"
    site_address: str | None = "12 High St"


# ----- Endpoints -----
@router.get("")
async def list_jobs(session: AsyncSession = Depends(get_session)):
    rows = (await session.execute(select(Job))).scalars().all()
    return [
        {
            "id": r.id,
            "title": r.title,
            "customer_name": getattr(r, "customer_name", None),
            "site_address": r.site_address,
            "created_at": r.created_at,
        }
        for r in rows
    ]


@router.post("", status_code=201)
async def create_job(
    payload: JobIn = Body(default=JobIn()),
    session: AsyncSession = Depends(get_session),
):
    job = Job(
        title=payload.title,
        customer_name=payload.customer_name,
        site_address=payload.site_address,
    )
    session.add(job)
    await session.commit()
    await session.refresh(job)
    return {"id": job.id}

