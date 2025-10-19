import os
import httpx

OSRM_BASE = os.getenv("OSRM_BASE", "https://router.project-osrm.org")

async def route_polyline(coords: list[tuple[float, float]]):
    """
    coords: [(lng, lat), ...] in driving order (home -> stop1 -> stop2 ...)
    returns: {"distance_m": int, "duration_s": int, "geometry": str|None}
    """
    if len(coords) < 2:
        return {"distance_m": 0, "duration_s": 0, "geometry": None}

    coord_str = ";".join([f"{lng},{lat}" for (lng, lat) in coords])
    url = f"{OSRM_BASE}/route/v1/driving/{coord_str}?overview=full&geometries=polyline6&steps=false"

    async with httpx.AsyncClient(timeout=20) as cx:
        r = await cx.get(url)
        r.raise_for_status()
        data = r.json()
        routes = data.get("routes") or []
        if not routes:
            return {"distance_m": 0, "duration_s": 0, "geometry": None}
        rt = routes[0]
        return {
            "distance_m": int(rt["distance"]),
            "duration_s": int(rt["duration"]),
            "geometry": rt["geometry"],
        }

