# app/routers/jobs.py
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from sqlalchemy import insert, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.models import Job

router = APIRouter(prefix="/jobs", tags=["jobs"])


# ---------- Schemas ----------
class JobCreate(BaseModel):
    title: str
    customer_name: Optional[str] = None
    site_address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    customer_phone: Optional[str] = None
    customer_email: Optional[str] = None
    customer_id: Optional[int] = None  # optional FK if you add Customers table


class JobOut(BaseModel):
    id: int
    title: str
    customer_name: Optional[str] = None
    site_address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    customer_phone: Optional[str] = None
    customer_email: Optional[str] = None
    customer_id: Optional[int] = None
    created_at: Optional[str] = None  # ISO string from DB

    class Config:
        from_attributes = True  # pydantic v2: allow ORM object -> model


# ---------- Routes ----------
@router.post("", status_code=201)
async def create_job(payload: JobCreate, session: AsyncSession = Depends(get_session)):
    """
    Create a job. Accepts coords & contact fields so map markers can appear.
    Returns: {"id": <new_job_id>}
    """
    stmt = (
        insert(Job)
        .values(
            title=payload.title,
            customer_name=payload.customer_name,
            site_address=payload.site_address,
            latitude=payload.latitude,
            longitude=payload.longitude,
            customer_phone=payload.customer_phone,
            customer_email=payload.customer_email,
            customer_id=payload.customer_id,
        )
        .returning(Job.id)
    )

    result = await session.execute(stmt)
    row = result.first()
    if not row:
        # Highly unlikely, but keeps the contract clean
        await session.rollback()
        raise HTTPException(status_code=500, detail="failed to create job")

    (job_id,) = row
    await session.commit()
    return {"id": job_id}


@router.get("", response_model=List[JobOut])
async def list_jobs(session: AsyncSession = Depends(get_session)):
    """
    Basic list for dashboard/dev panel.
    """
    q = select(Job).order_by(Job.created_at.asc())
    res = await session.execute(q)
    rows = res.scalars().all()
    return rows


