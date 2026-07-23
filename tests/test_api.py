from unittest.mock import patch

from fastapi.testclient import TestClient

from src.api.app import app
from src.llm.base import LLMResponse

client = TestClient(app)


class _FakeClient:
    def is_configured(self) -> bool:
        return True

    def chat(self, messages, tools=None):
        return LLMResponse(content="Employees get 20 annual leave days.", tool_calls=[])


def test_health_endpoint():
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert isinstance(body["providers"], list)


def test_providers_endpoint():
    resp = client.get("/providers")
    assert resp.status_code == 200
    names = {p["name"] for p in resp.json()}
    assert {"ollama", "openai", "gemini", "claude"} <= names


def test_chat_endpoint_rejects_empty_query():
    resp = client.post("/chat", json={"query": "   ", "provider": "ollama"})
    assert resp.status_code == 400


def test_chat_endpoint_rejects_unknown_provider():
    resp = client.post("/chat", json={"query": "hi", "provider": "does-not-exist"})
    assert resp.status_code == 400


def test_chat_endpoint_returns_structured_response_and_history_round_trips():
    with patch("src.llm.chat_service.get_client", return_value=_FakeClient()):
        resp = client.post("/chat", json={"query": "What is the leave policy?", "provider": "ollama"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["answer"] == "Employees get 20 annual leave days."
    assert "confidence" in body
    session_id = body["session_id"]

    history_resp = client.get(f"/history/{session_id}")
    assert history_resp.status_code == 200
    turns = history_resp.json()
    assert len(turns) == 1
    assert turns[0]["query"] == "What is the leave policy?"


def test_chat_endpoint_provider_not_configured_returns_503():
    resp = client.post("/chat", json={"query": "hi", "provider": "openai"})
    assert resp.status_code == 503
