"""Pydantic request/response schemas for the FastAPI layer."""
from pydantic import BaseModel


class ChatRequest(BaseModel):
    query: str
    provider: str = "ollama"
    session_id: str | None = None


class ToolCallResult(BaseModel):
    tool: str
    arguments: dict
    result: dict


class ChatResponse(BaseModel):
    session_id: str
    provider: str
    answer: str
    source: str
    confidence: float
    tool_calls: list[ToolCallResult]


class ProviderStatus(BaseModel):
    name: str
    configured: bool


class HistoryTurn(BaseModel):
    session_id: str
    provider: str
    query: str
    answer: str
    tool_calls: list[dict]
    created_at: str


class HealthResponse(BaseModel):
    status: str
    database: str
    providers: list[ProviderStatus]
