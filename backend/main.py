from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from api.llm import router as llm_router
from api.pdf import router as pdf_router
from api.tts import router as tts_router
from api.config import router as config_router
from core.config import PDF_STORAGE_DIR
from core.config_store import load_config
from core.logging import configure_logging
from core.state import runtime_state


app = FastAPI(title="Leitor PDF Offline", version="1.0.0")
configure_logging()
PDF_STORAGE_DIR.mkdir(parents=True, exist_ok=True)

initial_config = load_config()
runtime_state.selected_voice = str(initial_config.get("selected_voice", "piper_ptbr_cadu"))
runtime_state.current_page = int(initial_config.get("last_page", 1))

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tts_router, prefix="/api", tags=["tts"])
app.include_router(llm_router, prefix="/api", tags=["llm"])
app.include_router(pdf_router, prefix="/api", tags=["pdf"])
app.include_router(config_router, prefix="/api", tags=["config"])

frontend_dist = Path(__file__).resolve().parent / "static"
if frontend_dist.exists():
    app.mount("/assets", StaticFiles(directory=frontend_dist / "assets"), name="assets")

    @app.get("/")
    async def root() -> FileResponse:
        return FileResponse(frontend_dist / "index.html")

    @app.get("/{full_path:path}")
    async def spa_fallback(full_path: str):
        if full_path.startswith("api/"):
            return {"mensagem": "Endpoint não encontrado"}

        candidate = frontend_dist / full_path
        if candidate.exists() and candidate.is_file():
            return FileResponse(candidate)

        return FileResponse(frontend_dist / "index.html")

else:

    @app.get("/")
    async def root() -> dict[str, str]:
        return {
            "mensagem": "Backend do leitor PDF ativo. Compile o frontend com 'cd frontend && npm run build' para servir a interface integrada.",
        }
