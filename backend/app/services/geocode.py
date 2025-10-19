import re, httpx

POSTCODES_BASE = "https://api.postcodes.io"

def _clean_postcode(pc: str) -> str:
    # Uppercase, remove non-alphanum, put a single space before last 3 chars if UK-format
    s = re.sub(r"[^A-Za-z0-9]", "", pc or "").upper()
    if len(s) > 3:
        return s[:-3] + " " + s[-3:]
    return s

async def geocode_postcode_uk(postcode: str) -> dict:
    """Return {'postcode_norm','lat','lng'} or raise httpx.HTTPStatusError."""
    pc = _clean_postcode(postcode)
    url = f"{POSTCODES_BASE}/postcodes/{pc}"
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.get(url)
        if r.status_code == 404:
            return {"error": "postcode_not_found", "postcode": pc}
        r.raise_for_status()
        data = r.json()["result"]
        return {"postcode_norm": data["postcode"], "lat": data["latitude"], "lng": data["longitude"]}
