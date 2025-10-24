# app/services/job_notifications.py
from datetime import datetime
from typing import Dict
from app.services.whatsapp import send_template  # your existing helper

def _maps_link(lat: float, lon: float) -> str:
    return f"https://www.google.com/maps/dir/?api=1&destination={lat},{lon}"

async def send_job_assign_to_staff(staff_msisdn: str, payload: Dict):
    # Assumed placeholder order: crew, job_ref, address, postcode, start_dt, maps_link
    params = [
        payload["crew_name"],
        payload["job_ref"],
        payload["address_line"],
        payload["postcode"],
        payload["start_dt"].strftime("%d/%m/%Y %H:%M"),
        _maps_link(payload["site_lat"], payload["site_lng"]),
    ]
    components = [{"type": "body", "parameters": [{"type":"text","text":p} for p in params]}]
    return await send_template(staff_msisdn, "job_assign_v1", components)

async def send_on_route_to_customer(customer_msisdn: str, eta_minutes: int):
    comps = [{"type":"body","parameters":[{"type":"text","text":str(eta_minutes)}]}]
    return await send_template(customer_msisdn, "on_route_v1", comps)

