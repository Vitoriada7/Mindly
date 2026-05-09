import asyncio
import logging
import os
import re
import time
from pathlib import Path
from typing import Any

from app.config.settings import settings
from app.models.analysis_result import SpeechAnalysisResult
from app.services.providers.base_speech_provider import BaseSpeechProvider
from app.utils.audio_converter import convert_to_wav_16k_mono

logger = logging.getLogger(__name__)

LANGUAGE_TOKENS = {
    "zh": "chinese",
    "en": "english",
    "yue": "cantonese",
    "ja": "japanese",
    "ko": "korean",
    "nospeech": "nospeech",
}

EMOTION_TO_SENTIMENT = {
    "HAPPY": "positive",
    "SURPRISED": "positive",
    "NEUTRAL": "neutral",
    "SAD": "negative",
    "ANGRY": "negative",
    "FEARFUL": "negative",
    "DISGUSTED": "negative",
    "UNKNOWN": "neutral",
}


class SenseVoiceProvider(BaseSpeechProvider):
    name = "sensevoice"

    _model: Any | None = None
    _postprocess: Any | None = None
    _load_lock = asyncio.Lock()

    async def analyze(self, audio_path: Path) -> SpeechAnalysisResult:
        logger.info("Starting SenseVoice analysis: audio=%s size=%s", audio_path, audio_path.stat().st_size)
        started_at = time.perf_counter()

        wav_path = convert_to_wav_16k_mono(audio_path)
        try:
            model = await self._get_model()
            result = await asyncio.to_thread(self._generate, model, wav_path)
            raw_text = self._extract_raw_text(result)
            transcription = self._clean_transcription(raw_text)
            emotion = self._extract_emotion(raw_text)
            sentiment = EMOTION_TO_SENTIMENT.get(emotion.upper(), "neutral")

            elapsed_ms = round((time.perf_counter() - started_at) * 1000, 2)
            logger.info(
                "SenseVoice analysis finished: language=%s emotion=%s sentiment=%s elapsed_ms=%s",
                self._extract_language(raw_text),
                emotion,
                sentiment,
                elapsed_ms,
            )

            return SpeechAnalysisResult(
                transcription=transcription,
                emotion=emotion.lower(),
                sentiment=sentiment,
                confidence=settings.sensevoice_default_confidence,
                provider=self.name,
            )
        except Exception:
            logger.exception("SenseVoice analysis failed: audio=%s", audio_path)
            raise RuntimeError("Falha ao processar audio com SenseVoice.")
        finally:
            if wav_path.exists():
                wav_path.unlink(missing_ok=True)

    async def _get_model(self) -> Any:
        if self.__class__._model is not None:
            return self.__class__._model

        async with self.__class__._load_lock:
            if self.__class__._model is None:
                logger.info(
                    "Loading SenseVoice model: model=%s device=%s language=%s",
                    settings.sensevoice_model,
                    settings.sensevoice_device,
                    settings.sensevoice_language,
                )
                self.__class__._model, self.__class__._postprocess = await asyncio.to_thread(self._load_model)
                logger.info("SenseVoice model loaded successfully.")

        return self.__class__._model

    def _load_model(self) -> tuple[Any, Any]:
        self._prepare_ffmpeg_for_funasr()
        model_path = self._resolve_model_path()
        remote_code_path = self._resolve_remote_code_path(model_path)

        try:
            from funasr import AutoModel
            from funasr.utils.postprocess_utils import rich_transcription_postprocess
        except ImportError as exc:
            raise RuntimeError(
                "Dependencias do SenseVoice ausentes. Execute `pip install -r requirements.txt` no backend-ai."
            ) from exc

        model = AutoModel(
            model=str(model_path),
            trust_remote_code=True,
            remote_code=remote_code_path,
            device=settings.sensevoice_device,
            disable_update=True,
            **self._vad_kwargs(),
        )

        return model, rich_transcription_postprocess

    def _resolve_model_path(self) -> Path | str:
        configured = Path(settings.sensevoice_model)
        if configured.exists():
            return configured

        if settings.sensevoice_model == "iic/SenseVoiceSmall":
            cached = Path.home() / ".cache" / "modelscope" / "hub" / "iic" / "SenseVoiceSmall"
            if cached.exists():
                return cached

        return settings.sensevoice_model

    def _vad_kwargs(self) -> dict[str, Any]:
        if not settings.sensevoice_use_vad:
            return {}

        return {
            "vad_model": "fsmn-vad",
            "vad_kwargs": {"max_single_segment_time": 30000},
        }

    def _resolve_remote_code_path(self, model_path: Path | str) -> str:
        cwd_candidate = Path.cwd() / "model.py"
        if cwd_candidate.exists():
            return "./model.py"

        if isinstance(model_path, Path):
            candidate = model_path / "model.py"
            if candidate.exists():
                return str(candidate).replace("\\", "/")

        raise RuntimeError(
            "model.py do SenseVoice nao encontrado. Baixe o arquivo oficial do repositorio "
            "FunAudioLLM/SenseVoice e salve como model.py no diretorio do modelo."
        )

    def _prepare_ffmpeg_for_funasr(self) -> None:
        if settings.ffmpeg_path != "ffmpeg":
            ffmpeg_dir = str(Path(settings.ffmpeg_path).parent)
        else:
            try:
                import imageio_ffmpeg

                ffmpeg_dir = str(self._ensure_funasr_ffmpeg_wrapper(Path(imageio_ffmpeg.get_ffmpeg_exe())).parent)
            except Exception as exc:
                logger.warning("Could not resolve imageio-ffmpeg executable before importing FunASR: %s", exc)
                return

        os.environ["PATH"] = ffmpeg_dir + os.pathsep + os.environ.get("PATH", "")
        logger.info("Prepared ffmpeg for FunASR: ffmpeg_dir=%s", ffmpeg_dir)

    def _ensure_funasr_ffmpeg_wrapper(self, source: Path) -> Path:
        wrapper_dir = Path(settings.temp_audio_dir).parent / "bin"
        wrapper_dir.mkdir(parents=True, exist_ok=True)
        wrapper_path = wrapper_dir / "ffmpeg.exe"

        if not wrapper_path.exists() or wrapper_path.stat().st_size != source.stat().st_size:
            wrapper_path.write_bytes(source.read_bytes())

        return wrapper_path

    def _generate(self, model: Any, wav_path: Path) -> Any:
        logger.info("Running SenseVoice inference: wav=%s", wav_path)
        return model.generate(
            input=str(wav_path),
            cache={},
            language=settings.sensevoice_language,
            use_itn=settings.sensevoice_use_itn,
            batch_size_s=settings.sensevoice_batch_size_s,
            merge_vad=True,
            merge_length_s=settings.sensevoice_merge_length_s,
        )

    def _extract_raw_text(self, result: Any) -> str:
        if not result:
            raise RuntimeError("SenseVoice retornou resultado vazio.")

        first = result[0]
        if isinstance(first, dict) and "text" in first:
            return str(first["text"])

        raise RuntimeError(f"Formato inesperado de resposta do SenseVoice: {type(first)!r}")

    def _clean_transcription(self, raw_text: str) -> str:
        postprocess = self.__class__._postprocess
        if postprocess is None:
            return re.sub(r"<\|[^|]+?\|>", "", raw_text).strip()

        text = str(postprocess(raw_text)).strip()
        return text or re.sub(r"<\|[^|]+?\|>", "", raw_text).strip()

    def _extract_language(self, raw_text: str) -> str:
        match = re.search(r"<\|(zh|en|yue|ja|ko|nospeech)\|>", raw_text, flags=re.IGNORECASE)
        if not match:
            return "unknown"
        return LANGUAGE_TOKENS.get(match.group(1).lower(), "unknown")

    def _extract_emotion(self, raw_text: str) -> str:
        match = re.search(
            r"<\|(HAPPY|SAD|ANGRY|NEUTRAL|FEARFUL|DISGUSTED|SURPRISED|UNKNOWN|emo_unk)\|>",
            raw_text,
            flags=re.IGNORECASE,
        )
        if not match:
            logger.warning("SenseVoice emotion token not found in output: %s", raw_text)
            return "UNKNOWN"

        emotion = match.group(1).upper()
        return "UNKNOWN" if emotion == "EMO_UNK" else emotion
