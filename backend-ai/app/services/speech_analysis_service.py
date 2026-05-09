from pathlib import Path

from app.config.settings import settings
from app.models.analysis_result import SpeechAnalysisResult
from app.services.providers.provider_factory import SpeechProviderFactory


class SpeechAnalysisService:
    def __init__(self) -> None:
        self.provider = SpeechProviderFactory.create(settings.speech_provider)

    async def analyze(self, audio_path: Path) -> SpeechAnalysisResult:
        return await self.provider.analyze(audio_path)
