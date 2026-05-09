from pydantic import BaseModel, Field


class SpeechAnalysisResult(BaseModel):
    transcription: str
    emotion: str
    sentiment: str
    confidence: float = Field(ge=0.0, le=1.0)
    provider: str
