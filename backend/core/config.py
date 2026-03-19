from pathlib import Path
from pydantic import BaseModel


BASE_DIR = Path(__file__).resolve().parents[2]
MODELS_DIR = BASE_DIR / "models" / "tts"
CONFIG_PATH = BASE_DIR / "config.json"
PDF_STORAGE_DIR = BASE_DIR / "backend" / "storage" / "pdfs"


class AppConfig(BaseModel):
    ollama_base_url: str = "http://localhost:11434"
    default_ollama_model: str = "qwen2.5:14b-instruct-q4_K_M"
    default_tts_voice: str = "piper_ptbr_cadu"
    theme: str = "claro"
    last_page: int = 1


DEFAULT_CONFIG = AppConfig()
