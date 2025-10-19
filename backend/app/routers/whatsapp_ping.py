from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.whatsapp import send_template

router = APIRouter(prefix="/whatsapp", tags=["whatsapp"])

class PingPayload(BaseModel):
    to_msisdn: str  # digits only, e.g. 447850044844

@router.post("/send-hello")
async def send_hello(payload: PingPayload):
    try:
        return await send_template(payload.to_msisdn, "hello_world", [])
    except Exception as e:
        raise HTTPException(502, str(e))
