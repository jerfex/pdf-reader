from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from core.config_store import update_config
from core.state import runtime_state
from services.tts.service import TTS_SERVICE
from services.tts.voice_manager import SUPPORTED_VOICES, VoiceManager


router = APIRouter()
voice_manager = VoiceManager()


class VoiceDownloadRequest(BaseModel):
    voice_name: str


class TTSStreamQuery(BaseModel):
    text: str
    voice: str = "piper_ptbr_cadu"


@router.get("/voices")
async def list_voices() -> dict[str, list[dict[str, str | bool]]]:
    return {"vozes": voice_manager.list_voices()}


@router.post("/voices/download")
async def download_voice(payload: VoiceDownloadRequest) -> dict[str, str]:
    if payload.voice_name not in SUPPORTED_VOICES:
        raise HTTPException(status_code=400, detail="Voz não suportada")

    voice_manager.download_voice(payload.voice_name)
    return {"mensagem": f"Voz {payload.voice_name} instalada com sucesso"}


@router.get("/tts/stream")
async def stream_tts(text: str, voice: str = "piper_ptbr_cadu") -> StreamingResponse:
    if voice not in SUPPORTED_VOICES:
        raise HTTPException(status_code=400, detail="Voz não suportada")

    runtime_state.selected_voice = voice
    update_config(selected_voice=voice)
    stream = TTS_SERVICE.stream(text=text, voice=voice)
    return StreamingResponse(stream, media_type="audio/wav")


@router.post("/tts/pause")
async def pause_tts() -> dict[str, str]:
    await TTS_SERVICE.pause()
    return {"mensagem": "Leitura pausada"}


@router.post("/tts/resume")
async def resume_tts() -> dict[str, str]:
    await TTS_SERVICE.resume()
    return {"mensagem": "Leitura retomada"}


@router.post("/tts/stop")
async def stop_tts() -> dict[str, str]:
    await TTS_SERVICE.stop()
    return {"mensagem": "Leitura interrompida"}
