"""Google Gemini provider client. Requires GEMINI_API_KEY to be configured."""
from google import genai

from src.llm.base import ChatMessage, LLMClient, LLMResponse, ProviderNotConfiguredError
from src.utils.config import get_settings

_ROLE_MAP = {"assistant": "model", "user": "user", "system": "user", "tool": "user"}


class GeminiClient(LLMClient):
    name = "gemini"

    def __init__(self) -> None:
        self.settings = get_settings()

    def is_configured(self) -> bool:
        return bool(self.settings.gemini_api_key)

    def chat(self, messages: list[ChatMessage], tools: list[dict] | None = None) -> LLMResponse:
        if not self.is_configured():
            raise ProviderNotConfiguredError(
                "Gemini is not configured. Set GEMINI_API_KEY in your .env to use this provider."
            )

        client = genai.Client(api_key=self.settings.gemini_api_key)
        history = [
            {"role": _ROLE_MAP[m.role], "parts": [{"text": m.content}]}
            for m in messages[:-1]
            if m.content
        ]
        last = messages[-1]
        chat = client.chats.create(model=self.settings.gemini_model, history=history)
        response = chat.send_message(last.content)
        return LLMResponse(content=response.text, tool_calls=[], raw={"text": response.text})
