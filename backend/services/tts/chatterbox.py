from collections.abc import AsyncIterator

from services.tts.base import BaseTTSEngine
from services.tts.synthetic_stream import generate_realtime_pcm


class ChatterboxEngine(BaseTTSEngine):
    async def stream_pcm(self, text: str, sample_rate: int = 22050) -> AsyncIterator[bytes]:
        async for chunk in generate_realtime_pcm(text=text, sample_rate=sample_rate):
            yield chunk
