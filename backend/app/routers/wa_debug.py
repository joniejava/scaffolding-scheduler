from fastapi import APIRouter
import os

router = APIRouter(prefix="/wa-debug", tags=["wa-debug"])

@router.get("/env")
def env_debug():
    token = os.getenv("WHATSAPP_TOKEN", "")
    return {
        "phone_number_id": os.getenv("WHATSAPP_PHONE_NUMBER_ID"),
        "lang": os.getenv("WHATSAPP_LANG"),
        "token_len": len(token),
    }
