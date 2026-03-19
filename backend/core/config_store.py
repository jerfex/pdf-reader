import json
from pathlib import Path

from core.config import CONFIG_PATH


def load_config() -> dict[str, str | int]:
    if not CONFIG_PATH.exists():
        payload = {
            "selected_voice": "piper_ptbr_cadu",
            "theme": "claro",
            "last_page": 1,
        }
        save_config(payload)
        return payload

    content = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    return {
        "selected_voice": content.get("selected_voice", "piper_ptbr_cadu"),
        "theme": content.get("theme", "claro"),
        "last_page": int(content.get("last_page", 1)),
    }


def save_config(payload: dict[str, str | int]) -> None:
    CONFIG_PATH.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def update_config(**updates: str | int) -> dict[str, str | int]:
    current = load_config()
    current.update(updates)
    save_config(current)
    return current
