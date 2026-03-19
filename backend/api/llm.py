from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from requests import RequestException

from core.config import DEFAULT_CONFIG
from services.llm.ollama_client import OllamaClient


router = APIRouter()
ollama_client = OllamaClient(base_url=DEFAULT_CONFIG.ollama_base_url)


class LLMRequest(BaseModel):
    text: str
    model: str = DEFAULT_CONFIG.default_ollama_model


@router.post("/llm/ask")
async def ask_llm(payload: LLMRequest) -> dict[str, str]:
    try:
        answer = ollama_client.ask(prompt=payload.text, model=payload.model)
        return {"resposta": answer}
    except RequestException as exc:
        raise HTTPException(status_code=502, detail=f"Erro ao consultar Ollama: {exc}") from exc


@router.post("/llm/summarize")
async def summarize_llm(payload: LLMRequest) -> dict[str, str]:
    try:
        answer = ollama_client.summarize(text=payload.text, model=payload.model)
        return {"resposta": answer}
    except RequestException as exc:
        raise HTTPException(status_code=502, detail=f"Erro ao consultar Ollama: {exc}") from exc


@router.post("/llm/explain")
async def explain_llm(payload: LLMRequest) -> dict[str, str]:
    try:
        answer = ollama_client.explain(text=payload.text, model=payload.model)
        return {"resposta": answer}
    except RequestException as exc:
        raise HTTPException(status_code=502, detail=f"Erro ao consultar Ollama: {exc}") from exc
