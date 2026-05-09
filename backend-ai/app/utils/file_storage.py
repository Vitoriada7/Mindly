from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from app.config.settings import settings


async def save_temp_upload(file: UploadFile) -> Path:
    temp_dir = Path(settings.temp_audio_dir)
    temp_dir.mkdir(parents=True, exist_ok=True)

    suffix = Path(file.filename or "audio.webm").suffix or ".webm"
    destination = temp_dir / f"{uuid4()}{suffix}"

    content = await file.read()
    destination.write_bytes(content)

    return destination
