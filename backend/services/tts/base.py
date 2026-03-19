from abc import ABC, abstractmethod
from collections.abc import AsyncIterator


class BaseTTSEngine(ABC):
    def __init__(self, voice_name: str) -> None:
        self.voice_name = voice_name

    @abstractmethod
    async def stream_pcm(self, text: str, sample_rate: int = 22050) -> AsyncIterator[bytes]:
        raise NotImplementedError
