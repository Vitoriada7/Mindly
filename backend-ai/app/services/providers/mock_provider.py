from pathlib import Path

from app.models.analysis_result import SpeechAnalysisResult
from app.services.providers.base_speech_provider import BaseSpeechProvider


class MockSpeechProvider(BaseSpeechProvider):
    name = "mock"

    async def analyze(self, audio_path: Path) -> SpeechAnalysisResult:
        size_kb = max(audio_path.stat().st_size / 1024, 1)
        confidence = min(0.95, 0.72 + (size_kb / 1000))

        return SpeechAnalysisResult(
            transcription="Transcricao simulada para validar o fluxo local do diario de voz.",
            emotion="neutral",
            sentiment="neutral",
            confidence=round(confidence, 2),
            provider=self.name,
        )
