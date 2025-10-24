from __future__ import annotations
import os, sys
from logging.config import fileConfig
from alembic import context
from sqlalchemy import engine_from_config, pool
from dotenv import load_dotenv

# Load .env next to backend/
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

config = context.config

# Force sync driver for Alembic
url = config.get_main_option("sqlalchemy.url") or os.getenv("DATABASE_URL","")
if url and "+asyncpg" in url:
    url = url.replace("+asyncpg","+psycopg")
    config.set_main_option("sqlalchemy.url", url)

# Prefer a sync driver for Alembic to avoid MissingGreenlet with asyncpg
alembic_url = os.getenv("ALEMBIC_DATABASE_URL")
if not alembic_url:
    env_url = os.getenv("DATABASE_URL")
    if env_url:
        # If app URL is asyncpg, coerce to psycopg for migrations
        if env_url.startswith("postgresql+asyncpg://"):
            alembic_url = env_url.replace("+asyncpg", "+psycopg")
        else:
            alembic_url = env_url
# Set URL into Alembic config if we have one
if alembic_url:
    config.set_main_option("sqlalchemy.url", alembic_url)

if os.getenv("DATABASE_URL"):
    url = os.getenv("DATABASE_URL")
    if url.startswith("postgresql+asyncpg://"):
        url = url.replace("+asyncpg", "+psycopg")
    config.set_main_option("sqlalchemy.url", url)

# logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# make 'app' importable (backend/ on sys.path)
sys.path.append(os.path.dirname(os.path.dirname(__file__)))  # => backend/
from app.models import Base  # << uses your Base + models metadata
target_metadata = Base.metadata

def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(url=url, target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
