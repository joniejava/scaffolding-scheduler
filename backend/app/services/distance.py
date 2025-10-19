import os, httpx
OSRM_BASE = os.getenv("OSRM_BASE", "https://router.project-osrm.org")

def _fmt(lng: float, lat: float) -> str:
    return f"{lng:.5f},{lat:.5f}"

async def osrm_travel_minutes(a_lat: float, a_lng: float, b_lat: float, b_lng: float) -> int:
    url = f"{OSRM_BASE}/route/v1/driving/{_fmt(a_lng,a_lat)};{_fmt(b_lng,b_lat)}"
    params = {"overview":"false","alternatives":"false","steps":"false"}
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.get(url, params=params)
        r.raise_for_status()
        data = r.json()
        secs = data["routes"][0]["duration"]
        return max(1, round(secs/60))
