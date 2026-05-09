from pathlib import Path

from app.models.analysis_result import SpeechAnalysisResult
from app.services.providers.base_speech_provider import BaseSpeechProvider


class WhisperProvider(BaseSpeechProvider):
    name = "whisper"

    async def analyze(self, audio_path: Path) -> SpeechAnalysisResult:
        raise NotImplementedError(
            "WhisperProvider ainda nao foi integrado. Configure SPEECH_PROVIDER=sensevoice ou SPEECH_PROVIDER=mock."
        )
