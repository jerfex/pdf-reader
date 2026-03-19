import asyncio
import json
import subprocess
import tempfile
import wave
from collections.abc import AsyncIterator
from pathlib import Path

from loguru import logger
from piper.download_voices import download_voice

from core.config import MODELS_DIR
from services.tts.base import BaseTTSEngine


class PiperEngine(BaseTTSEngine):
    def __init__(self, voice_name: str = "piper_ptbr_cadu") -> None:
        super().__init__(voice_name=voice_name)
        self.sample_rate = 22050
        self._voice_id = "pt_BR-cadu-medium"
        self._voice_dir = MODELS_DIR / "piper"
        self._model_path = self._voice_dir / f"{self._voice_id}.onnx"
        self._config_path = self._voice_dir / f"{self._voice_id}.onnx.json"

    def _ensure_voice(self) -> None:
        self._voice_dir.mkdir(parents=True, exist_ok=True)
        if not self._model_path.exists() or not self._config_path.exists():
            logger.info("Baixando voz Piper {}", self._voice_id)
            download_voice(self._voice_id, self._voice_dir)

        try:
            payload = json.loads(self._config_path.read_text(encoding="utf-8"))
            sample_rate = payload.get("audio", {}).get("sample_rate")
            if isinstance(sample_rate, int) and sample_rate > 0:
                self.sample_rate = sample_rate
        except Exception:
            self.sample_rate = 22050

    def _synthesize_to_wav(self, text: str) -> Path:
        self._ensure_voice()
        with tempfile.NamedTemporaryFile(prefix="piper_", suffix=".wav", delete=False) as handle:
            output_path = Path(handle.name)

        process = subprocess.run(
            [
                "piper",
                "-m",
                str(self._model_path),
                "-c",
                str(self._config_path),
                "-f",
                str(output_path),
            ],
            input=text.encode("utf-8"),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )

        if process.returncode != 0:
            error = process.stderr.decode("utf-8", errors="ignore")
            raise RuntimeError(f"Falha no Piper: {error}")

        return output_path

    async def stream_pcm(self, text: str, sample_rate: int = 22050) -> AsyncIterator[bytes]:
        if not text.strip():
            return

        wav_path = await asyncio.to_thread(self._synthesize_to_wav, text)
        try:
            with wave.open(str(wav_path), "rb") as wav_file:
                chunk_size = 4096
                while True:
                    chunk = wav_file.readframes(chunk_size // 2)
                    if not chunk:
                        break
                    yield chunk
                    await asyncio.sleep(0)
        finally:
            wav_path.unlink(missing_ok=True)
