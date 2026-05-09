from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Mindly AI Service"
    speech_provider: str = "sensevoice"
    temp_audio_dir: str = "tmp/audio"
    cors_origins: list[str] = ["http://localhost:8080", "http://localhost:4200"]
    log_level: str = "INFO"

    sensevoice_model: str = "iic/SenseVoiceSmall"
    sensevoice_device: str = "cpu"
    sensevoice_language: str = "auto"
    sensevoice_use_itn: bool = True
    sensevoice_use_vad: bool = False
    sensevoice_batch_size_s: int = 60
    sensevoice_merge_length_s: int = 15
    sensevoice_default_confidence: float = 0.85
    ffmpeg_path: str = "ffmpeg"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
