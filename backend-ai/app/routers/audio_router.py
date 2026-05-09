from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.models.analysis_result import SpeechAnalysisResult
from app.services.speech_analysis_service import SpeechAnalysisService
from app.utils.file_storage import save_temp_upload

router = APIRouter(tags=["audio"])


@router.post("/analyze-audio", response_model=SpeechAnalysisResult)
async def analyze_audio(file: UploadFile = File(...)) -> SpeechAnalysisResult:
    if not file.content_type or not file.content_type.startswith("audio/"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="O arquivo enviado precisa ser um audio.",
        )

    audio_path = await save_temp_upload(file)
    service = SpeechAnalysisService()

    try:
        return await service.analyze(audio_path)
    except NotImplementedError as exc:
        raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
