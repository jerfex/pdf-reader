import asyncio
import os
import re
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

import numpy as np
from loguru import logger

from core.config import MODELS_DIR
from services.tts.base import BaseTTSEngine
from services.tts.synthetic_stream import generate_realtime_pcm


class XTTSv2Engine(BaseTTSEngine):
    _tts_model: Any = None
    _model_checked: bool = False

    def __init__(self, voice_name: str) -> None:
        super().__init__(voice_name=voice_name)
        self._model_dir = MODELS_DIR / "xtts"

    def _split_text(self, text: str) -> list[str]:
        normalized = re.sub(r"\s+", " ", text).strip()
        if not normalized:
            return []
        chunks = [chunk.strip() for chunk in re.split(r"(?<=[.!?])\s+", normalized) if chunk.strip()]
        return chunks if chunks else [normalized]

    def _load_model_once(self) -> None:
        if XTTSv2Engine._model_checked:
            return

        XTTSv2Engine._model_checked = True
        os.environ.setdefault("COQUI_TOS_AGREED", "1")
        try:
            from TTS.api import TTS
            import torch

            config_path = self._model_dir / "config.json"
            candidate_files = [
                self._model_dir / "model.pth",
                self._model_dir / "model.safetensors",
                self._model_dir / "best_model.pth",
            ]
            model_path = next((path for path in candidate_files if path.exists()), None)

            gpu_enabled = torch.cuda.is_available()

            if config_path.exists() and model_path is not None:
                logger.info("Carregando XTTS v2 local de {}", self._model_dir)
                XTTSv2Engine._tts_model = TTS(
                    model_path=str(model_path),
                    config_path=str(config_path),
                    progress_bar=False,
                    gpu=gpu_enabled,
                )
            else:
                logger.info("Carregando XTTS v2 por nome de modelo padrão")
                XTTSv2Engine._tts_model = TTS(
                    model_name="tts_models/multilingual/multi-dataset/xtts_v2",
                    progress_bar=False,
                    gpu=gpu_enabled,
                )
        except Exception as exc:
            logger.warning("XTTS v2 indisponível, usando fallback sintético: {}", exc)
            XTTSv2Engine._tts_model = None

    async def _synthesize_segment(self, segment: str) -> bytes | None:
        self._load_model_once()
        tts_model = XTTSv2Engine._tts_model
        if tts_model is None:
            return None

        def run_tts() -> np.ndarray:
            last_error: Exception | None = None

            try:
                speakers = getattr(tts_model, "speakers", None)
                if speakers:
                    waveform = tts_model.tts(text=segment, speaker=speakers[0], language="pt")
                    return np.array(waveform, dtype=np.float32)
            except Exception as exc:
                last_error = exc

            try:
                waveform = tts_model.tts(text=segment, language="pt")
                return np.array(waveform, dtype=np.float32)
            except Exception as exc:
                last_error = exc

            if last_error is not None:
                raise last_error
            raise RuntimeError("Falha desconhecida no XTTS")

        try:
            waveform = await asyncio.to_thread(run_tts)
            waveform = np.clip(waveform, -1.0, 1.0)
            pcm = (waveform * 32767.0).astype(np.int16)
            return pcm.tobytes()
        except Exception as exc:
            logger.warning("Falha no segmento XTTS, fallback sintético: {}", exc)
            return None

    async def stream_pcm(self, text: str, sample_rate: int = 22050) -> AsyncIterator[bytes]:
        for segment in self._split_text(text):
            pcm = await self._synthesize_segment(segment)
            if pcm is not None:
                chunk_size = 4096
                for idx in range(0, len(pcm), chunk_size):
                    yield pcm[idx : idx + chunk_size]
                    await asyncio.sleep(0)
                continue

            async for synthetic in generate_realtime_pcm(text=segment, sample_rate=sample_rate):
                yield synthetic
