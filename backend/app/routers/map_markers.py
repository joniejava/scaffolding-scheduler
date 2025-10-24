from __future__ import annotations
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.models.core import Job, JobPhase

router = APIRouter(prefix="/map", tags=["map"])

def _fake_lat_lng(seed: int) -> tuple[float, float]:
    # Deterministic scatter near central London; replace with real geocode later.
    base_lat, base_lng = 51.5074, -0.1278
    lat = base_lat + ((seed % 100) - 50) * 0.001
    lng = base_lng + (((seed // 100) % 100) - 50) * 0.001
    return lat, lng

@router.get("/markers")
async def markers(session: AsyncSession = Depends(get_session)):
    """
    Minimal, JSON-safe payload: only plain columns we control.
    Avoids ORM objects / enums / datetimes directly.
    """
    stmt = (
        select(
            JobPhase.id.label("phase_id"),
            JobPhase.job_id,
            JobPhase.type,          # SQLA Enum; we'll str() it
            JobPhase.status,        # SQLA Enum; we'll str() it
            JobPhase.start_dt,
            JobPhase.end_dt,
            Job.title,
            Job.site_address,
            Job.customer_name,
        )
        .join(Job, Job.id == JobPhase.job_id)
        .order_by(JobPhase.start_dt.desc())
        .limit(200)
    )
    res = await session.execute(stmt)
    out = []
    for row in res.mappings():  # row is a Mapping[str, Any]
        pid = int(row["phase_id"])
        lat, lng = _fake_lat_lng(pid)
        out.append({
            "phase_id": pid,
            "job_id": int(row["job_id"]) if row["job_id"] is not None else None,
            "title": row["title"],
            "address": row["site_address"],
            "status": str(row["status"]) if row["status"] is not None else None,
            "type": str(row["type"]) if row["type"] is not None else None,
            "start": row["start_dt"].isoformat() if row["start_dt"] else None,
            "end": row["end_dt"].isoformat() if row["end_dt"] else None,
            "customer_name": row["customer_name"],
            "lat": float(lat),
            "lng": float(lng),
        })
    return JSONResponse(out)

@router.get("/markers/ping")
async def ping():
    return {"ok": True}
