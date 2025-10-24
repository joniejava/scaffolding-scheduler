import os
from app.services.wa_audit import wa_audit_insert

API = "https://graph.facebook.com/v21.0"
PNID = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
TOKEN = os.getenv("WHATSAPP_TOKEN")
LANG = os.getenv("WHATSAPP_LANG", "en_GB")
DRY = os.getenv("WHATSAPP_DRY_RUN", "false").lower() == "true"
DB_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@127.0.0.1:5432/postgres")

async def _wa_post(path: str, json: dict):
    if DRY:
        resp = {"dry_run": True, "path": path, "payload": json}
        return 200, resp
    # real call
    import httpx
    headers = {"Authorization": f"Bearer {TOKEN}"}
    async with httpx.AsyncClient(timeout=20) as c:
        r = await c.post(f"{API}/{path}", headers=headers, json=json)
        try:
            return r.status_code, r.json()
        except Exception:
            return r.status_code, {"text": await r.aread()}

async def send_template(to_msisdn: str, template: str, components=None,
                        *, job_id: int | None = None, phase_id: int | None = None):
    payload = {
        "messaging_product": "whatsapp",
        "to": to_msisdn,
        "type": "template",
        "template": {"name": template, "language": {"code": LANG}}
    }
    if components:
        payload["template"]["components"] = components

    status, resp = await _wa_post(f"{PNID}/messages", payload)
    # Audit insert (always, even in DRY)
    try:
        wa_audit_insert(DB_URL, to_msisdn=to_msisdn, template=template,
                        payload=payload, result={"status": status, "resp": resp},
                        job_id=job_id, phase_id=phase_id)
    except Exception as e:
        # don't fail the request because of audit
        pass
    return {"status": status, "resp": resp}

