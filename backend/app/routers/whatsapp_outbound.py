import os
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.whatsapp import send_template

router = APIRouter(prefix="/whatsapp", tags=["whatsapp"])

# Read template name from env; defaults to hello_world for testing
TEMPLATE_NAME = os.getenv("WHATSAPP_TEMPLATE", "hello_world")

class SendJobRefPayload(BaseModel):
    to_msisdn: str               # e.g. 447850044844 (no +)
    job_ref: str | None = None   # only needed if the template has {{1}}

@router.post("/send-job-ref")
async def send_job_ref(payload: SendJobRefPayload):
    # Build components only if a variable is supplied (so hello_world works too)
    components = []
    if payload.job_ref:
        components = [{
            "type": "body",
            "parameters": [{"type": "text", "text": payload.job_ref}]
        }]
    try:
        return await send_template(payload.to_msisdn, TEMPLATE_NAME, components)
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))
