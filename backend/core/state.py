from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class RuntimeState:
    current_pdf_path: Path | None = None
    current_page: int = 1
    selected_voice: str = "piper_ptbr_cadu"
    tts_paused: bool = False
    tts_stop_requested: bool = False
    active_tts_session_id: str | None = None
    metadata: dict[str, str] = field(default_factory=dict)


runtime_state = RuntimeState()
