from fastapi import APIRouter
from pydantic import BaseModel

from core.config_store import load_config, update_config


router = APIRouter()


class ThemeRequest(BaseModel):
    theme: str


@router.get("/config")
async def get_config() -> dict[str, str | int]:
    return load_config()


@router.post("/config/theme")
async def set_theme(payload: ThemeRequest) -> dict[str, str | int]:
    selected = payload.theme if payload.theme in {"claro", "escuro"} else "claro"
    return update_config(theme=selected)
