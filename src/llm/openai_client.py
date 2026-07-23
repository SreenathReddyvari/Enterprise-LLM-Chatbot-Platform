"""OpenAI provider client. Requires OPENAI_API_KEY to be configured."""
from openai import OpenAI

from src.llm.base import ChatMessage, LLMClient, LLMResponse, ProviderNotConfiguredError, ToolCall
from src.utils.config import get_settings


class OpenAIClient(LLMClient):
    name = "openai"

    def __init__(self) -> None:
        self.settings = get_settings()

    def is_configured(self) -> bool:
        return bool(self.settings.openai_api_key)

    def chat(self, messages: list[ChatMessage], tools: list[dict] | None = None) -> LLMResponse:
        if not self.is_configured():
            raise ProviderNotConfiguredError(
                "OpenAI is not configured. Set OPENAI_API_KEY in your .env to use this provider."
            )

        client = OpenAI(api_key=self.settings.openai_api_key)
        payload_messages = [
            {"role": m.role, "content": m.content, **({"name": m.name} if m.name else {})}
            for m in messages
        ]
        response = client.chat.completions.create(
            model=self.settings.openai_model,
            messages=payload_messages,
            tools=tools or None,
        )
        choice = response.choices[0].message
        tool_calls = [
            ToolCall(id=tc.id, name=tc.function.name, arguments=_safe_json(tc.function.arguments))
            for tc in (choice.tool_calls or [])
        ]
        return LLMResponse(
            content=choice.content or "", tool_calls=tool_calls, raw=response.model_dump()
        )


def _safe_json(raw: str) -> dict:
    import json

    try:
        return json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        return {}
