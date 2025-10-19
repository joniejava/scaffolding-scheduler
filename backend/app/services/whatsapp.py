import os, httpx
from dotenv import load_dotenv
load_dotenv()

WHATSAPP_BASE = "https://graph.facebook.com/v21.0"
PHONE_NUMBER_ID = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
TOKEN = os.getenv("WHATSAPP_TOKEN")
WHATSAPP_LANG = os.getenv("WHATSAPP_LANG", "en_US")  # en_US for hello_world; switch to en_GB etc. later

def _headers():
    return {"Authorization": f"Bearer {TOKEN}"}

async def send_template(to_msisdn: str, template: str, components: list):
    url = f"{WHATSAPP_BASE}/{PHONE_NUMBER_ID}/messages"
    payload = {
        "messaging_product": "whatsapp",
        "to": to_msisdn,
        "type": "template",
        "template": {
            "name": template,
            "language": {"code": WHATSAPP_LANG},
            "components": components
        }
    }
    async with httpx.AsyncClient(timeout=20) as client:
        r = await client.post(url, headers=_headers(), json=payload)
        if r.status_code >= 400:
            print("WA ERROR", r.status_code, r.text)
            r.raise_for_status()
        return r.json()
