import asyncio
import struct
import uuid
from collections.abc import AsyncIterator

from core.state import runtime_state
from services.tts.f5e2_engine import F5E2Engine
from services.tts.kokoro_engine import KokoroEngine
from services.tts.piper_engine import PiperEngine
from services.tts.pocket_engine import PocketTTSEngine
from services.tts.xtts import XTTSv2Engine


class TTSService:
    def __init__(self) -> None:
        self.pause_event = asyncio.Event()
        self.pause_event.set()
        self.stop_event = asyncio.Event()

    def _wav_header(self, sample_rate: int = 22050) -> bytes:
        channels = 1
        bits_per_sample = 16
        byte_rate = sample_rate * channels * (bits_per_sample // 8)
        block_align = channels * (bits_per_sample // 8)
        data_size = 0x7FFFFFFF

        return b"".join(
            [
                b"RIFF",
                struct.pack("<I", 36 + data_size),
                b"WAVE",
                b"fmt ",
                struct.pack("<I", 16),
                struct.pack("<H", 1),
                struct.pack("<H", channels),
                struct.pack("<I", sample_rate),
                struct.pack("<I", byte_rate),
                struct.pack("<H", block_align),
                struct.pack("<H", bits_per_sample),
                b"data",
                struct.pack("<I", data_size),
            ]
        )

    def _engine_for_voice(self, voice: str):
        if voice == "piper_ptbr_cadu":
            return PiperEngine(voice)
        if voice == "pocket_tts":
            return PocketTTSEngine(voice)
        if voice == "kokoro_82m":
            return KokoroEngine(voice)
        if voice in {"f5_tts", "e2_tts"}:
            return F5E2Engine(voice)
        if voice == "xtts":
            return XTTSv2Engine(voice)
        raise ValueError(f"Voz não suportada: {voice}")

    async def stream(self, text: str, voice: str) -> AsyncIterator[bytes]:
        session_id = str(uuid.uuid4())
        runtime_state.active_tts_session_id = session_id
        runtime_state.tts_stop_requested = False
        self.stop_event.clear()
        self.pause_event.set()

        engine = self._engine_for_voice(voice)
        sample_rate = getattr(engine, "sample_rate", 22050)
        yield self._wav_header(sample_rate=sample_rate)

        async for pcm_chunk in engine.stream_pcm(text, sample_rate=sample_rate):
            while not self.pause_event.is_set():
                await asyncio.sleep(0.05)

            if self.stop_event.is_set() or runtime_state.active_tts_session_id != session_id:
                break

            yield pcm_chunk

        runtime_state.tts_stop_requested = True

    async def pause(self) -> None:
        runtime_state.tts_paused = True
        self.pause_event.clear()

    async def resume(self) -> None:
        runtime_state.tts_paused = False
        self.pause_event.set()

    async def stop(self) -> None:
        runtime_state.tts_stop_requested = True
        self.stop_event.set()
        self.pause_event.set()


TTS_SERVICE = TTSService()
