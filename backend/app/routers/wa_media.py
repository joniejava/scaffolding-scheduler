from __future__ import annotations
import os, base64
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
import httpx
from dotenv import load_dotenv

# reload .env each call so you can rotate quickly in dev
load_dotenv(os.path.join(os.path.dirname(__file__), "..", "..", ".env"))

PNID = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
TOKEN = os.getenv("WHATSAPP_TOKEN")
APP_DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "app_data"))

router = APIRouter(prefix="/wa", tags=["whatsapp"])

class SendPhotoBody(BaseModel):
    to_msisdn: str = Field(..., description="E.164 msisdn e.g. 447... (no +)")
    url: str = Field(..., description="Local URL returned by API, e.g. /static/photos/xyz.jpg")

@router.post("/send-photo")
async def send_photo(body: SendPhotoBody):
    if not PNID or not TOKEN:
        raise HTTPException(status_code=500, detail="WhatsApp creds missing in .env")

    # Map local /static/... URL to filesystem path under app_data/
    if not body.url.startswith("/static/"):
        raise HTTPException(status_code=400, detail="url must start with /static/")
    rel = body.url[len("/static/"):]  # e.g. photos/xyz.jpg
    fs_path = os.path.join(APP_DATA_DIR, rel)
    fs_path = os.path.normpath(fs_path)
    if not fs_path.startswith(APP_DATA_DIR) or not os.path.isfile(fs_path):
        raise HTTPException(status_code=404, detail="file not found")

    # 1) Upload media bytes to WA Cloud API → media_id
    media_upload_url = f"https://graph.facebook.com/v21.0/{PNID}/media"
    headers = {"Authorization": f"Bearer {TOKEN}"}
    filename = os.path.basename(fs_path)
    try:
        with open(fs_path, "rb") as f:
            data = {"messaging_product": "whatsapp"}
            files = {"file": (filename, f, "image/jpeg")}
            async with httpx.AsyncClient(timeout=30) as client:
                up_res = await client.post(media_upload_url, headers=headers, data=data, files=files)
        if up_res.status_code >= 400:
            raise HTTPException(status_code=502, detail=f"media upload failed: {up_res.status_code} {up_res.text}")
        media_id = up_res.json().get("id")
        if not media_id:
            raise HTTPException(status_code=502, detail="media upload returned no id")

        # 2) Send the image message using media_id
        msg_url = f"https://graph.facebook.com/v21.0/{PNID}/messages"
        payload = {
            "messaging_product": "whatsapp",
            "to": body.to_msisdn,
            "type": "image",
            "image": {"id": media_id, "caption": filename},
        }
        async with httpx.AsyncClient(timeout=30) as client:
            msg_res = await client.post(msg_url, headers={**headers, "Content-Type":"application/json"}, json=payload)
        if msg_res.status_code >= 400:
            raise HTTPException(status_code=502, detail=f"send failed: {msg_res.status_code} {msg_res.text}")
        return {"ok": True, "media_id": media_id, "message": msg_res.json()}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
