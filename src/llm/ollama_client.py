"""Ollama provider client (local, no API key required) - talks to a local `ollama serve`."""
import httpx

from src.llm.base import ChatMessage, LLMClient, LLMResponse, ProviderNotConfiguredError, ToolCall
from src.utils.config import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


class OllamaClient(LLMClient):
    name = "ollama"

    def __init__(self) -> None:
        self.settings = get_settings()

    def is_configured(self) -> bool:
        try:
            resp = httpx.get(f"{self.settings.ollama_base_url}/api/tags", timeout=2.0)
            return resp.status_code == 200
        except httpx.HTTPError:
            return False

    def chat(self, messages: list[ChatMessage], tools: list[dict] | None = None) -> LLMResponse:
        if not self.is_configured():
            raise ProviderNotConfiguredError(
                "Ollama is not reachable at "
                f"{self.settings.ollama_base_url}. Run 'ollama serve' and "
                f"'ollama pull {self.settings.ollama_model}' first."
            )

        payload = {
            "model": self.settings.ollama_model,
            "messages": [
                {"role": m.role, "content": m.content} for m in messages if m.role != "tool"
            ]
            + [
                {"role": "tool", "content": m.content, "name": m.name}
                for m in messages
                if m.role == "tool"
            ],
            "stream": False,
        }
        if tools:
            payload["tools"] = tools

        try:
            resp = httpx.post(
                f"{self.settings.ollama_base_url}/api/chat", json=payload, timeout=60.0
            )
            resp.raise_for_status()
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code == 404:
                raise ProviderNotConfiguredError(
                    f"Model '{self.settings.ollama_model}' is not pulled. "
                    f"Run: ollama pull {self.settings.ollama_model}"
                ) from exc
            raise

        data = resp.json()
        message = data.get("message", {})
        tool_calls = [
            ToolCall(
                id=str(i),
                name=tc["function"]["name"],
                arguments=tc["function"].get("arguments", {}),
            )
            for i, tc in enumerate(message.get("tool_calls", []) or [])
        ]
        return LLMResponse(content=message.get("content", ""), tool_calls=tool_calls, raw=data)
