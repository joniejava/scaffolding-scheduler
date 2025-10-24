# app/routers/dispatch.py
from datetime import datetime
from fastapi import APIRouter
from app.services.job_notifications import (
    send_job_assign_to_staff,
    send_on_route_to_customer,
)

router = APIRouter(prefix="/jobs", tags=["dispatch"])

# TODO: replace with real DB lookup
async def _load_job(job_id: int):
    return {
        "crew_name": "Crew A",
        "job_ref": f"JOB-{job_id}",
        "address_line": "Mill Rd. Scaffold",
        "postcode": "SW1A 1AA",
        "start_dt": datetime(2025, 10, 22, 9, 0),
        "site_lat": 51.5014, "site_lng": -0.1419,
        "staff_msisdn": "447700900002",
        "customer_msisdn": "447700900001",
    }

@router.post("/{job_id}/send-to-staff")
async def send_to_staff(job_id: int):
    job = await _load_job(job_id)
    return await send_job_assign_to_staff(job["staff_msisdn"], job)

@router.post("/phases/{phase_id}/on-route")
async def on_route(phase_id: int):
    job = await _load_job(phase_id)  # stub reuse
    eta_minutes = 22  # TODO: compute from OSRM
    return await send_on_route_to_customer(job["customer_msisdn"], eta_minutes)

