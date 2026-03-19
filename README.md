# Leitor PDF Offline com TTS e IA Local

Aplicação web local para leitura de PDF em tela cheia, streaming de voz em tempo real e interação com LLM local via Ollama.

## Stack

- Backend: FastAPI (Python 3.11+)
- Frontend: React + Vite
- PDF: PDF.js (via react-pdf)
- IA local: Ollama em `http://localhost:11434`

## Estrutura

- `backend/` API e serviços
- `frontend/` interface web em pt-BR
- `models/tts/` armazenamento local de vozes
- `config.json` preferências (voz, tema, última página)

## Pré-requisitos

- Node.js 18+ e npm
- Python 3.11+
- Ollama instalado e em execução (`http://localhost:11434`)

Opcional (recomendado): ambiente virtual Python (`venv`).

## Execução unificada (recomendado)

Compile o frontend para dentro do backend e rode apenas o FastAPI.

Na raiz do projeto (`pdf-reader/`), execute:

```bash
cd frontend
npm install
npm run build

cd ../backend
pip install -r requirements.txt
uvicorn main:app --reload
```

Acesse: `http://localhost:8000`

O build gera os arquivos em `backend/static`.

## Execução em desenvolvimento (frontend + backend separados)

Use dois terminais na raiz do projeto:

Terminal 1 (frontend):

```bash
cd frontend
npm install
npm run dev
```

Terminal 2 (backend):

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

Frontend: `http://localhost:5173`  
Backend: `http://localhost:8000`

## Erros comuns

- `npm install` com erro no `backend`: esse comando deve ser executado em `frontend/`.
- `pip install -r requirements.txt` com erro no `frontend`: esse comando deve ser executado em `backend/`.
- Ollama indisponível: verifique se o serviço está ativo em `http://localhost:11434`.

## Modelos Ollama suportados

- `qwen2.5:14b-instruct-q4_K_M`
- `qwen2.5:14b`

## APIs principais

- `GET /api/voices`
- `POST /api/voices/download`
- `GET /api/tts/stream`
- `POST /api/tts/pause`
- `POST /api/tts/resume`
- `POST /api/tts/stop`
- `POST /api/llm/ask`
- `POST /api/llm/summarize`
- `POST /api/llm/explain`
- `POST /api/pdf/open`
- `GET /api/pdf/page/{number}`

## Observação sobre TTS

A arquitetura de streaming está pronta para operação em tempo real com os engines permitidos (`Orpheus`, `XTTS v2`, `StyleTTS 2`, `Tortoise`, `Chatterbox`, `VibeVoice`).
Os adaptadores dos engines estão modularizados para troca por inferência de cada modelo local, mantendo o mesmo endpoint de streaming.
