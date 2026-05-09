from functools import lru_cache

from app.services.providers.base_speech_provider import BaseSpeechProvider
from app.services.providers.mock_provider import MockSpeechProvider
from app.services.providers.sensevoice_provider import SenseVoiceProvider
from app.services.providers.whisper_provider import WhisperProvider


class SpeechProviderFactory:
    _providers: dict[str, type[BaseSpeechProvider]] = {
        "sensevoice": SenseVoiceProvider,
        "mock": MockSpeechProvider,
        "whisper": WhisperProvider,
    }

    @classmethod
    def create(cls, provider_name: str = "sensevoice") -> BaseSpeechProvider:
        return _create_provider(provider_name.lower())


@lru_cache(maxsize=8)
def _create_provider(provider_name: str) -> BaseSpeechProvider:
    provider_class = SpeechProviderFactory._providers.get(provider_name)
    if provider_class is None:
        supported = ", ".join(sorted(SpeechProviderFactory._providers))
        raise ValueError(f"Provider '{provider_name}' nao suportado. Use um destes: {supported}.")
    return provider_class()
