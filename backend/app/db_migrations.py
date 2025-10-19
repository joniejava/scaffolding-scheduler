from sqlalchemy import text
from app.db import engine
from app.models_crew import Crew  # ensure table exists

def run_light_migrations():
    from app.db import Base
    Base.metadata.create_all(bind=engine)  # creates 'crews' table

    with engine.connect() as conn:
        conn.execute(text("ALTER TABLE job_phases ADD COLUMN IF NOT EXISTS service_minutes INT"))
        conn.execute(text("""
            DO $$
            BEGIN
               IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'phasepriority') THEN
                 CREATE TYPE phasepriority AS ENUM ('LOW','MED','HIGH');
               END IF;
            END$$;
        """))
        conn.execute(text("ALTER TABLE job_phases ADD COLUMN IF NOT EXISTS priority phasepriority DEFAULT 'MED' NOT NULL"))
        conn.execute(text("ALTER TABLE job_phases ADD COLUMN IF NOT EXISTS crew_id INT"))
        conn.execute(text("ALTER TABLE job_phases ADD COLUMN IF NOT EXISTS start_dt TIMESTAMP"))
        conn.execute(text("ALTER TABLE job_phases ADD COLUMN IF NOT EXISTS end_dt TIMESTAMP"))

        # Optional FK if you like (safe if crews exists)
        # conn.execute(text("ALTER TABLE job_phases ADD CONSTRAINT IF NOT EXISTS fk_job_phases_crew FOREIGN KEY (crew_id) REFERENCES crews(id)"))

        # Backfill null service_minutes with rough defaults by type if column 'type' exists
        try:
            conn.execute(text("""
              UPDATE job_phases SET service_minutes = COALESCE(service_minutes,
                CASE WHEN type = 'ERECT' THEN 360
                     WHEN type = 'DISMANTLE' THEN 240
                     ELSE 300 END)
              WHERE service_minutes IS NULL
            """))
        except Exception:
            pass
