import asyncio
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any
from urllib.request import urlretrieve

import numpy as np

from core.config import MODELS_DIR
from services.tts.base import BaseTTSEngine


class KokoroEngine(BaseTTSEngine):
    _engine: Any = None
    _model_checked: bool = False

    def __init__(self, voice_name: str = "kokoro_82m") -> None:
        super().__init__(voice_name=voice_name)
        self.sample_rate = 24000
        self._model_dir = MODELS_DIR / "kokoro"
        self._model_path = self._model_dir / "kokoro-v1.0.onnx"
        self._voices_path = self._model_dir / "voices-v1.0.bin"
        self._default_voice = "af_heart"
        self._default_lang = "en-us"

    def _load_model_once(self) -> None:
        if KokoroEngine._model_checked:
            return

        KokoroEngine._model_checked = True
        self._model_dir.mkdir(parents=True, exist_ok=True)
        if not self._model_path.exists():
            urlretrieve(
                "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx",
                self._model_path,
            )
        if not self._voices_path.exists():
            urlretrieve(
                "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin",
                self._voices_path,
            )

        from kokoro_onnx import Kokoro

        KokoroEngine._engine = Kokoro(
            model_path=str(self._model_path),
            voices_path=str(self._voices_path),
        )

    async def stream_pcm(self, text: str, sample_rate: int = 24000) -> AsyncIterator[bytes]:
        if not text.strip():
            return

        self._load_model_once()
        engine = KokoroEngine._engine
        if engine is None:
            return

        audio, _ = await asyncio.to_thread(
            engine.create,
            text,
            self._default_voice,
            1.0,
            self._default_lang,
        )
        waveform = np.array(audio, dtype=np.float32)
        waveform = np.clip(waveform, -1.0, 1.0)
        pcm = (waveform * 32767.0).astype(np.int16).tobytes()

        chunk_size = 4096
        for idx in range(0, len(pcm), chunk_size):
            yield pcm[idx : idx + chunk_size]
            await asyncio.sleep(0)
