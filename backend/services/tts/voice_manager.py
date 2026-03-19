from pathlib import Path
from urllib.request import urlretrieve

from huggingface_hub import snapshot_download
from loguru import logger
from piper.download_voices import download_voice as piper_download_voice

from core.config import MODELS_DIR


SUPPORTED_VOICES = [
    "piper_ptbr_cadu",
    "pocket_tts",
    "kokoro_82m",
    "f5_tts",
    "e2_tts",
    "xtts",
]

VOICE_MODEL_SOURCES = {
    "piper_ptbr_cadu": "pt_BR-cadu-medium",
    "pocket_tts": "runtime",
    "kokoro_82m": "thewh1teagle/kokoro-onnx:model-files-v1.0",
    "f5_tts": "SWivid/F5-TTS",
    "e2_tts": "SWivid/E2-TTS",
    "xtts": "coqui/XTTS-v2",
}


class VoiceManager:
    def __init__(self, models_root: Path = MODELS_DIR) -> None:
        self.models_root = models_root
        self.models_root.mkdir(parents=True, exist_ok=True)

    def list_voices(self) -> list[dict[str, str | bool]]:
        return [
            {
                "nome": voice,
                "instalado": self.is_installed(voice),
                "caminho": str(self.models_root / voice),
            }
            for voice in SUPPORTED_VOICES
        ]

    def download_voice(self, voice_name: str) -> None:
        if voice_name not in SUPPORTED_VOICES:
            raise ValueError(f"Voz não suportada: {voice_name}")

        if voice_name == "xtts":
            repo_id = VOICE_MODEL_SOURCES[voice_name]
            target_dir = self.models_root / voice_name
            target_dir.mkdir(parents=True, exist_ok=True)
            logger.info("Baixando voz {} de {}", voice_name, repo_id)
            snapshot_download(repo_id=repo_id, local_dir=target_dir, local_dir_use_symlinks=False)
            return

        if voice_name == "piper_ptbr_cadu":
            target_dir = self.models_root / "piper"
            target_dir.mkdir(parents=True, exist_ok=True)
            logger.info("Baixando voz Piper pt_BR-cadu-medium")
            piper_download_voice("pt_BR-cadu-medium", target_dir)
            return

        if voice_name == "kokoro_82m":
            target_dir = self.models_root / "kokoro"
            target_dir.mkdir(parents=True, exist_ok=True)
            model_path = target_dir / "kokoro-v1.0.onnx"
            voices_path = target_dir / "voices-v1.0.bin"
            if not model_path.exists():
                urlretrieve(
                    "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx",
                    model_path,
                )
            if not voices_path.exists():
                urlretrieve(
                    "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin",
                    voices_path,
                )
            return

        if voice_name == "pocket_tts":
            return

        if voice_name in {"f5_tts", "e2_tts"}:
            return

    def is_installed(self, voice_name: str) -> bool:
        if voice_name == "xtts":
            return (self.models_root / voice_name).exists()

        if voice_name == "piper_ptbr_cadu":
            base = self.models_root / "piper"
            return (base / "pt_BR-cadu-medium.onnx").exists() and (base / "pt_BR-cadu-medium.onnx.json").exists()

        if voice_name == "kokoro_82m":
            base = self.models_root / "kokoro"
            return (base / "kokoro-v1.0.onnx").exists() and (base / "voices-v1.0.bin").exists()

        if voice_name == "pocket_tts":
            return True

        if voice_name in {"f5_tts", "e2_tts"}:
            return True

        return False

    def load_voice(self, voice_name: str) -> Path:
        if not self.is_installed(voice_name):
            raise FileNotFoundError(f"A voz {voice_name} não está instalada")
        return self.models_root / voice_name
