import asyncio
import subprocess
import tempfile
import wave
from collections.abc import AsyncIterator
from pathlib import Path

from services.tts.base import BaseTTSEngine


class PocketTTSEngine(BaseTTSEngine):
    def __init__(self, voice_name: str = "pocket_tts") -> None:
        super().__init__(voice_name=voice_name)
        self.sample_rate = 24000

    def _synthesize_to_wav(self, text: str) -> Path:
        with tempfile.NamedTemporaryFile(prefix="pocket_", suffix=".wav", delete=False) as handle:
            output_path = Path(handle.name)

        process = subprocess.run(
            [
                "pocket-tts",
                "generate",
                "--text",
                text,
                "--device",
                "cpu",
                "--output-path",
                str(output_path),
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )

        if process.returncode != 0:
            error = process.stderr.decode("utf-8", errors="ignore")
            raise RuntimeError(f"Falha no Pocket-TTS: {error}")

        return output_path

    async def stream_pcm(self, text: str, sample_rate: int = 24000) -> AsyncIterator[bytes]:
        if not text.strip():
            return

        wav_path = await asyncio.to_thread(self._synthesize_to_wav, text)
        try:
            with wave.open(str(wav_path), "rb") as wav_file:
                self.sample_rate = wav_file.getframerate() or 24000
                chunk_size = 4096
                while True:
                    chunk = wav_file.readframes(chunk_size // 2)
                    if not chunk:
                        break
                    yield chunk
                    await asyncio.sleep(0)
        finally:
            wav_path.unlink(missing_ok=True)
