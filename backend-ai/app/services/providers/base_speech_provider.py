from abc import ABC, abstractmethod
from pathlib import Path

from app.models.analysis_result import SpeechAnalysisResult


class BaseSpeechProvider(ABC):
    name: str

    @abstractmethod
    async def analyze(self, audio_path: Path) -> SpeechAnalysisResult:
        """Analyze an audio file and return transcription plus emotional metadata."""
