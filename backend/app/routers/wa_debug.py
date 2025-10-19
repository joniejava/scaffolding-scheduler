from fastapi import APIRouter
import os
router = APIRouter(prefix="/wa-debug", tags=["whatsapp"])
@router.get("/env")
def env():
    t = os.getenv("WHATSAPP_TOKEN","")
    return {
        "phone_number_id": os.getenv("WHATSAPP_PHONE_NUMBER_ID"),
        "lang": os.getenv("WHATSAPP_LANG"),
        "token_len": len(t),
        "token_prefix": t[:10] if t else ""
    }
