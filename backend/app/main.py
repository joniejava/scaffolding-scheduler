from dotenv import load_dotenv
from pathlib import Path

# Load .env explicitly (dev) — override so changes apply without restart if reloaded elsewhere
load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env", override=True)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import crews
from app.routers import geocoding
from app.routers import jobs_debug
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)

@app.get("/healthz")
def healthz():
    return {"ok": True}

# --- Include routers (each guarded so missing files won't crash startup) ---
def _try_include(module_path: str, attr: str = "router"):
    try:
        mod = __import__(module_path, fromlist=[attr])
        app.include_router(getattr(mod, attr))
        print(f"Included router: {module_path}")
    except Exception as e:
        print(f"Skipped router {module_path}: {e}")

_try_include("app.routers.whatsapp_outbound")
_try_include("app.routers.whatsapp_ping")
_try_include("app.routers.wa_debug")
_try_include("app.routers.routing")
_try_include("app.routers.scheduler")  # optional if you have it

# --- Lightweight migrations (safe to run on each boot) ---
try:
    from app.db_migrations import run_light_migrations
    run_light_migrations()
    print("Migrations OK")
except Exception as e:
    print("Migration warning:", e)
app.include_router(crews.router)
app.include_router(geocoding.router)
app.include_router(jobs_debug.router)
