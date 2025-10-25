from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# Routers (deduped + correctly named)
from app.routers.map import router as map_router
from app.routers.jobs import router as jobs_router
from app.routers.phases import router as phases_router, jobs_router as jobs_phases_router
from app.routers.files import router as files_router
from app.routers.map_markers import router as map_markers_router
from app.routers.agenda import router as agenda_router
from app.routers.wa_media import router as wa_media_router

app = FastAPI(title="Scaffold Scheduler API", version="0.1.0")
# Dev CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
    max_age=86400,
)

@app.get("/healthz")
async def healthz():
    return {"ok": True}

# static for uploaded photos
app.mount("/static", StaticFiles(directory="app_data"), name="static")

# Include routers (after app is defined)
app.include_router(jobs_router)              # /jobs
app.include_router(phases_router)            # /phases
app.include_router(jobs_phases_router)       # /jobs/{job_id}/phases
app.include_router(files_router)             # /phases/{phase_id}/photos
app.include_router(map_markers_router)       # /map/markers
app.include_router(agenda_router)            # /phases/agenda, /phases/agenda/* 
app.include_router(wa_media_router)          # /wa/send-photo
