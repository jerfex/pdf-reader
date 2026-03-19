from pathlib import Path

import fitz
from fastapi import APIRouter, File, HTTPException, UploadFile
from loguru import logger

from core.config import PDF_STORAGE_DIR
from core.config_store import update_config
from core.state import runtime_state


router = APIRouter()


@router.post("/pdf/open")
async def open_pdf(file: UploadFile = File(...)) -> dict[str, str | int]:
    logger.info(
        "Recebido upload de PDF: filename='{}' content_type='{}'",
        file.filename,
        file.content_type,
    )
    if not file.filename.lower().endswith(".pdf"):
        logger.warning("Upload rejeitado por extensão inválida: {}", file.filename)
        raise HTTPException(status_code=400, detail="Arquivo inválido, envie um PDF")

    target_path = PDF_STORAGE_DIR / file.filename
    content = await file.read()
    logger.info("Tamanho do arquivo recebido: {} bytes", len(content))
    target_path.write_bytes(content)

    runtime_state.current_pdf_path = target_path
    runtime_state.current_page = 1
    update_config(last_page=1)

    try:
        with fitz.open(target_path) as document:
            page_count = document.page_count
    except Exception as exc:
        logger.exception("Falha ao abrir PDF com fitz: {}", exc)
        raise HTTPException(status_code=400, detail="Não foi possível processar o PDF") from exc

    logger.info("PDF aberto com sucesso: arquivo='{}' paginas={}", file.filename, page_count)

    return {
        "mensagem": "PDF carregado com sucesso",
        "arquivo": file.filename,
        "paginas": page_count,
    }


@router.get("/pdf/page/{number}")
async def get_page(number: int) -> dict[str, str | int]:
    pdf_path: Path | None = runtime_state.current_pdf_path
    if pdf_path is None or not pdf_path.exists():
        logger.warning("Solicitação de página sem PDF aberto")
        raise HTTPException(status_code=404, detail="Nenhum PDF aberto")

    try:
        with fitz.open(pdf_path) as document:
            if number < 1 or number > document.page_count:
                logger.warning("Número de página inválido: {} de {}", number, document.page_count)
                raise HTTPException(status_code=400, detail="Número de página inválido")

            runtime_state.current_page = number
            update_config(last_page=number)
            text = document[number - 1].get_text("text")
            logger.info("Página {} lida com sucesso do arquivo '{}'", number, pdf_path.name)
            return {
                "pagina": number,
                "paginas": document.page_count,
                "texto": text,
                "arquivo": pdf_path.name,
            }
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Falha ao ler página {} de '{}': {}", number, pdf_path.name, exc)
        raise HTTPException(status_code=500, detail="Erro ao ler página do PDF") from exc
