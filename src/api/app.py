"""FastAPI application exposing the chatbot as a REST API."""
from fastapi import FastAPI, HTTPException

from src.api.schemas import ChatRequest, ChatResponse, HealthResponse, HistoryTurn
from src.llm.base import ProviderNotConfiguredError
from src.llm.chat_service import export_history, list_providers, send_message
from src.monitoring.health import check_health
from src.utils.config import get_settings
from src.utils.logger import get_logger

settings = get_settings()
logger = get_logger(__name__)

app = FastAPI(title=settings.app_name, version="1.0.0")


@app.get("/health", response_model=HealthResponse)
def health() -> dict:
    return check_health()


@app.get("/providers")
def providers() -> list[dict]:
    return list_providers()


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> dict:
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="query must not be empty")
    try:
        return send_message(query=request.query, provider=request.provider, session_id=request.session_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except ProviderNotConfiguredError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/history/{session_id}", response_model=list[HistoryTurn])
def history(session_id: str) -> list[dict]:
    turns = export_history(session_id)
    for turn in turns:
        turn["created_at"] = turn["created_at"].isoformat()
    return turns
