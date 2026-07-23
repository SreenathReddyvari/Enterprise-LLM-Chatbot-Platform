from unittest.mock import patch

from src.llm import chat_service
from src.llm.base import LLMResponse, ToolCall


class _FakeSimpleClient:
    """Fake provider that answers directly without any tool calls."""

    def is_configured(self) -> bool:
        return True

    def chat(self, messages, tools=None):
        return LLMResponse(content="Employees get 20 annual leave days.", tool_calls=[])


class _FakeToolCallingClient:
    """Fake provider that calls a tool on the first hop, then answers on the second."""

    def __init__(self) -> None:
        self.calls = 0

    def is_configured(self) -> bool:
        return True

    def chat(self, messages, tools=None):
        self.calls += 1
        if self.calls == 1:
            return LLMResponse(
                content="",
                tool_calls=[ToolCall(id="1", name="get_leave_balance", arguments={"employee_id": "EMP001"})],
            )
        return LLMResponse(content="You have 12 days of leave remaining.", tool_calls=[])


def test_send_message_returns_structured_response():
    with patch.object(chat_service, "get_client", return_value=_FakeSimpleClient()):
        result = chat_service.send_message(query="What is the leave policy?", provider="ollama")

    assert result["answer"] == "Employees get 20 annual leave days."
    assert result["provider"] == "ollama"
    assert result["source"] == "llm"
    assert result["tool_calls"] == []
    assert result["session_id"]


def test_send_message_executes_tool_calls():
    with patch.object(chat_service, "get_client", return_value=_FakeToolCallingClient()):
        result = chat_service.send_message(query="Show my leave balance", provider="ollama")

    assert result["answer"] == "You have 12 days of leave remaining."
    assert len(result["tool_calls"]) == 1
    assert result["tool_calls"][0]["tool"] == "get_leave_balance"
    assert result["tool_calls"][0]["result"]["remaining_leave"] == 12


def test_send_message_persists_and_retrieves_history():
    with patch.object(chat_service, "get_client", return_value=_FakeSimpleClient()):
        first = chat_service.send_message(query="What is the leave policy?", provider="ollama")
        chat_service.send_message(
            query="Summarize it", provider="ollama", session_id=first["session_id"]
        )

    history = chat_service.export_history(first["session_id"])
    assert len(history) == 2
    assert history[0]["query"] == "What is the leave policy?"


def test_get_client_rejects_unknown_provider():
    try:
        chat_service.get_client("unknown-provider")
        assert False, "expected ValueError"
    except ValueError:
        pass
