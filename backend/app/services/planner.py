import os, math, asyncio
from datetime import datetime, timedelta, time
from typing import List, Dict, Any, Optional
from .distance import osrm_travel_minutes

TZ = "Europe/London"  # informational; we treat naive times as local day

def _parse_hhm(hm: str, default: str) -> time:
    try:
        hh, mm = (hm or default).split(":")
        return time(int(hh), int(mm))
    except Exception:
        hh, mm = default.split(":")
        return time(int(hh), int(mm))

def minutes_between(t1: datetime, t2: datetime) -> int:
    return max(0, round((t2 - t1).total_seconds()/60))

async def greedy_plan_for_crew(crew: Dict[str, Any], phases: List[Dict[str, Any]], work_date: str) -> Dict[str, Any]:
    """ phases items require: id, job_id, type, lat, lng, service_minutes, priority """
    if not phases:
        return {"crew_id": crew["id"], "stops": [], "totals": {"travel_min": 0, "service_min": 0}}

    # Working window
    wd_start = _parse_hhm(os.getenv("WORKDAY_START","07:00"), "07:00")
    wd_end   = _parse_hhm(os.getenv("WORKDAY_END","16:30"), "16:30")
    day = datetime.fromisoformat(work_date)  # naive local day
    cursor = datetime.combine(day.date(), wd_start)
    deadline = datetime.combine(day.date(), wd_end)
    max_jobs = int(os.getenv("MAX_JOBS_PER_DAY", crew.get("max_jobs_per_day") or 2))

    # Start at depot/home (if lat/lng present), otherwise first job origin-less
    origin = None
    if crew.get("home_lat") is not None and crew.get("home_lng") is not None:
        origin = {"lat": crew["home_lat"], "lng": crew["home_lng"]}
    remaining = phases.copy()
    route: List[Dict[str,Any]] = []
    travel_total = 0
    service_total = 0

    last_point = origin

    while remaining and len(route) < max_jobs:
        # pick nearest-next w.r.t current point (or depot if none yet)
        best = None
        for p in remaining:
            # skip if missing coords/service time
            if p.get("lat") is None or p.get("lng") is None or not p.get("service_minutes"):
                continue
            # travel from last_point (or 0 if first and no depot)
            if last_point:
                tmin = await osrm_travel_minutes(
                    last_point["lat"], last_point["lng"], p["lat"], p["lng"]
                )
            else:
                tmin = 0
            # ETA at job
            eta_start = cursor + timedelta(minutes=tmin)
            eta_end = eta_start + timedelta(minutes=int(p["service_minutes"]))
            # fits day?
            fits = (eta_end <= deadline)
            score = tmin + (0 if p.get("priority") == "HIGH" else 10 if p.get("priority") == "MED" else 20)
            if fits and (best is None or score < best["score"]):
                best = {"p": p, "tmin": tmin, "eta_start": eta_start, "eta_end": eta_end, "score": score}
        if not best:
            break  # nothing fits the remaining time
        # accept best
        p = best["p"]
        route.append({
            "phase_id": p["id"],
            "job_id": p.get("job_id"),
            "type": p.get("type"),
            "travel_min": best["tmin"],
            "service_min": int(p["service_minutes"]),
            "start_eta": best["eta_start"].isoformat(),
            "end_eta": best["eta_end"].isoformat(),
        })
        travel_total += best["tmin"]
        service_total += int(p["service_minutes"])
        cursor = best["eta_end"]
        last_point = {"lat": p["lat"], "lng": p["lng"]}
        remaining.remove(p)

    return {
        "crew_id": crew["id"],
        "stops": route,
        "totals": {"travel_min": travel_total, "service_min": service_total},
        "window": {"start": datetime.combine(day.date(), wd_start).isoformat(),
                   "end": datetime.combine(day.date(), wd_end).isoformat()},
    }
