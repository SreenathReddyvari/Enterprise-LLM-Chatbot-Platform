# Enterprise LLM Chatbot Platform

An end-to-end, multi-provider LLM chatbot for enterprise knowledge access (HR/IT/Travel policy Q&A), with prompt engineering, tool/function calling, structured JSON responses, conversation history, a REST API, and a chat dashboard.

## Architecture

```text
User (Streamlit dashboard / API client)
        │
        ▼
FastAPI  /chat  ──────────────► prompt_builder (system prompt + few-shot + history)
        │                              │
        │                              ▼
        │                    LLM provider (Ollama / OpenAI / Gemini / Claude)
        │                              │
        │                    tool call? ──► tool_handler (search_knowledge_base, get_leave_balance)
        │                              │
        │                    structured JSON response
        ▼
MongoDB (conversation history) — real Mongo in prod, in-memory mongomock for local dev
```

## Tech stack

Python · FastAPI · Streamlit · MongoDB · Ollama / OpenAI / Gemini / Claude · Docker · GitHub Actions

## Providers

| Provider | Requires | Notes |
|---|---|---|
| **Ollama** | Nothing (runs locally) | Default provider. Run `ollama serve` + `ollama pull <model>` first. |
| OpenAI | `OPENAI_API_KEY` | Full chat + tool calling. |
| Gemini | `GEMINI_API_KEY` | Chat only (no tool calling in this build). |
| Claude | `ANTHROPIC_API_KEY` | Chat only (no tool calling in this build). |

Providers without a configured key/connection return a clear `503 provider not configured` error instead of crashing or faking a response — check `/providers` or the sidebar to see what's usable.

## Project structure

See `src/` — `llm/` (provider clients, prompt building, tool calling, orchestration), `api/` (FastAPI), `dashboard/` (Streamlit), `database/` (MongoDB), `utils/`, `monitoring/`.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate      # Windows
pip install -r requirements.txt
copy .env.example .env      # then edit .env with any provider keys you have
```

### Run Ollama (default provider)

```bash
ollama serve
ollama pull llama3.2:3b
```

**If `ollama pull` hangs / fails with `context deadline exceeded`:** some networks (and some corporate-managed devices, regardless of network) block the certificate-revocation check Ollama's registry pull relies on. Confirm with:

```powershell
curl.exe -sS https://registry.ollama.ai/v2/
```

If that errors with `CRYPT_E_NO_REVOCATION_CHECK`, use the local-import fallback instead — it downloads the model over plain HTTPS via Python (which doesn't do that revocation check) and imports it into Ollama directly, without ever contacting the registry:

```bash
python -c "
import requests
url = 'https://huggingface.co/bartowski/Llama-3.2-3B-Instruct-GGUF/resolve/main/Llama-3.2-3B-Instruct-Q4_K_M.gguf'
r = requests.get(url, stream=True, timeout=30)
with open('models/llama-3.2-3b-instruct-q4_k_m.gguf', 'wb') as f:
    for chunk in r.iter_content(chunk_size=1024*1024):
        f.write(chunk)
"
ollama create llama3.2-local -f models/Modelfile
```

Then set `OLLAMA_MODEL=llama3.2-local` in `.env` (already the default in `.env.example` on this machine).

### Run the API

```bash
uvicorn src.api.app:app --reload --port 8060
```

Docs at http://localhost:8060/docs

### Run the dashboard

```bash
streamlit run src/dashboard/streamlit_app.py --server.port 8506
```

Open http://localhost:8506

## Tests

```bash
pytest -v
```

Tests use `mongomock` (no real DB needed) and mock the LLM provider layer so they run offline and deterministically; they don't call real LLM APIs.

## API

- `POST /chat` — `{query, provider, session_id?}` → `{session_id, provider, answer, source, confidence, tool_calls}`
- `GET /history/{session_id}` — full conversation history for a session
- `GET /providers` — which providers are configured
- `GET /health` — health check (DB + provider status)

## Docker

```bash
docker compose -f docker/docker-compose.yml up --build
```

Runs MongoDB, the API (port 8060), and the dashboard (port 8506). Ollama itself is not containerized — the API container reaches it via `host.docker.internal:11434`, so make sure `ollama serve` is running on the host.

## Deployment

- **Render** (demo): point a Web Service at `docker/Dockerfile` for the API, and a second service for the Streamlit dashboard; set env vars from `.env.example`.
- **Azure App Service / AWS EC2**: build and push the Docker image, then run with the same environment variables. Point `MONGO_URI` at a managed MongoDB (Atlas, DocumentDB, or Cosmos DB Mongo API).

## Known environment limitation

On this development machine, `ollama pull` fails due to TLS certificate-revocation checking being blocked at the device level (confirmed to persist across networks, including home wifi — not a code issue). Worked around via the local-import fallback documented above (`models/Modelfile` + a plain-HTTPS Python download), which imports the model into Ollama without ever contacting the registry.
