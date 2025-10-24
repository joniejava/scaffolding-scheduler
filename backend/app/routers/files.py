from __future__ import annotations
import os, uuid
from datetime import datetime, timezone
from typing import Optional
from pathlib import Path

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from PIL import Image, ExifTags

from app.db import get_session
from app.models.core import JobPhase, Photo

router = APIRouter(prefix="/phases", tags=["photos"])

# Resolve backend root (this file is at backend/app/routers/files.py)
BACKEND_DIR = Path(__file__).resolve().parents[2]
APP_DATA_DIR = BACKEND_DIR / "app_data"
PHOTO_DIR = APP_DATA_DIR / "photos"
PHOTO_DIR.mkdir(parents=True, exist_ok=True)

def _exif_datetime_taken(p: Path) -> Optional[datetime]:
    try:
        with Image.open(p) as img:
            exif = img.getexif()
            if not exif:
                return None
            tag_map = {ExifTags.TAGS.get(k, k): v for k, v in exif.items()}
            val = tag_map.get("DateTimeOriginal") or tag_map.get("DateTime")
            if not val:
                return None
            # 'YYYY:MM:DD HH:MM:SS' (treat as UTC if tzless)
            return datetime.strptime(val, "%Y:%m:%d %H:%M:%S").replace(tzinfo=timezone.utc)
    except Exception:
        return None

def _validate_image(file_path: Path) -> str:
    """Open with Pillow and ensure JPEG or PNG; return normalized extension including dot."""
    try:
        with Image.open(file_path) as img:
            fmt = (img.format or "").upper()
            if fmt == "JPEG":
                return ".jpg"
            if fmt == "PNG":
                return ".png"
            raise ValueError(f"unsupported format: {fmt}")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"invalid image: {e}")

@router.post("/{phase_id}/photos", status_code=201)
async def upload_photo(
    phase_id: int,
    file: UploadFile = File(...),
    kind: str = Form("SITE"),
    session: AsyncSession = Depends(get_session),
):
    phase = (await session.execute(select(JobPhase).where(JobPhase.id == phase_id))).scalar_one_or_none()
    if not phase:
        raise HTTPException(status_code=404, detail=f"phase {phase_id} not found")

    # Write to tmp, validate with Pillow, then possibly rename extension
    original_ext = (os.path.splitext(file.filename or "")[1] or "").lower()
    tmp_name = f"{uuid.uuid4().hex}{original_ext or ''}"
    tmp_path = PHOTO_DIR / tmp_name
    with open(tmp_path, "wb") as out:
        out.write(await file.read())

    # Validate and normalize ext
    norm_ext = _validate_image(tmp_path)
    final_name = tmp_path.stem + norm_ext
    final_path = tmp_path.with_name(final_name)
    if final_path != tmp_path:
        tmp_path.rename(final_path)

    taken = _exif_datetime_taken(final_path)

    # URL via StaticFiles mount at /static pointing to backend/app_data
    rel = final_path.relative_to(APP_DATA_DIR).as_posix()
    url = f"/static/{rel}"

    photo = Photo(phase_id=phase_id, path=str(final_path), url=url, kind=kind, taken_ts=taken)
    session.add(photo)
    await session.commit()
    await session.refresh(photo)
    return {"id": photo.id, "url": photo.url, "kind": photo.kind, "taken_ts": photo.taken_ts}

@router.get("/{phase_id}/photos")
async def list_photos(phase_id: int, session: AsyncSession = Depends(get_session)):
    rows = (await session.execute(select(Photo).where(Photo.phase_id == phase_id))).scalars().all()
    return [{
        "id": p.id, "url": p.url, "kind": p.kind,
        "taken_ts": p.taken_ts, "created_at": p.created_at
    } for p in rows]
