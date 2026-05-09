import logging
import os
import subprocess
from pathlib import Path
from uuid import uuid4

from app.config.settings import settings

logger = logging.getLogger(__name__)


def convert_to_wav_16k_mono(audio_path: Path) -> Path:
    output_dir = Path(settings.temp_audio_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{audio_path.stem}-{uuid4().hex}.wav"

    logger.info("Converting audio with ffmpeg: input=%s output=%s", audio_path, output_path)

    errors: list[str] = []
    for ffmpeg_executable in _ffmpeg_candidates():
        command = [
            ffmpeg_executable,
            "-y",
            "-i",
            str(audio_path),
            "-ac",
            "1",
            "-ar",
            "16000",
            "-vn",
            str(output_path),
        ]

        try:
            completed = subprocess.run(
                command,
                check=True,
                capture_output=True,
                text=True,
            )
            if completed.stderr:
                logger.debug("ffmpeg output: %s", completed.stderr)
            logger.info("Audio converted successfully using ffmpeg=%s", ffmpeg_executable)
            return output_path
        except (FileNotFoundError, OSError, subprocess.CalledProcessError) as exc:
            error = str(exc)
            if isinstance(exc, subprocess.CalledProcessError):
                error = exc.stderr or error
            logger.warning("ffmpeg candidate failed: executable=%s error=%s", ffmpeg_executable, error)
            errors.append(f"{ffmpeg_executable}: {error}")

    raise RuntimeError(
        "Falha ao converter audio webm/opus para wav. Instale o ffmpeg, corrija o PATH "
        "ou configure FFMPEG_PATH. Detalhes: " + " | ".join(errors)
    )


def _ffmpeg_candidates() -> list[str]:
    candidates = [settings.ffmpeg_path]

    if settings.ffmpeg_path == "ffmpeg":
        try:
            import imageio_ffmpeg

            bundled = imageio_ffmpeg.get_ffmpeg_exe()
            if bundled and os.path.exists(bundled):
                candidates.append(bundled)
        except Exception as exc:
            logger.debug("imageio-ffmpeg fallback unavailable: %s", exc)

    seen: set[str] = set()
    return [candidate for candidate in candidates if not (candidate in seen or seen.add(candidate))]
