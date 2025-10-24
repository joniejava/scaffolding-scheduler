# app/routers/messages.py
from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Dict, Any
from app.services.whatsapp import send_template

router = APIRouter(prefix="/messages", tags=["messages"])

class OutboundCreate(BaseModel):
    to_msisdn: str
    template: str
    parameters: List[str] = []      # body placeholders
    job_id: int | None = None
    phase_id: int | None = None

@router.post("/outbound")
async def create_outbound(body: OutboundCreate):
    comps = [{"type": "body",
              "parameters": [{"type": "text", "text": p} for p in body.parameters]}] if body.parameters else None
    return await send_template(body.to_msisdn, body.template, comps,
                               job_id=body.job_id, phase_id=body.phase_id)

@router.get("/outbound/latest")
async def latest_outbound():
    # Quick peek without ORM
    import psycopg, json, os
    DB_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@127.0.0.1:5432/postgres")
    with psycopg.connect(DB_URL) as conn, conn.cursor() as cur:
        cur.execute("""SELECT id, ts, to_msisdn, template_name,
                              payload::text, result::text
                       FROM outbound_messages
                       ORDER BY ts DESC LIMIT 20""")
        rows = cur.fetchall()
    return [
        {"id": r[0], "ts": r[1], "to": r[2], "template": r[3],
         "payload": r[4], "result": r[5]} for r in rows
    ]

