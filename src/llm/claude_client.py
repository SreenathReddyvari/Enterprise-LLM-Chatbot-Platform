"""Anthropic Claude provider client. Requires ANTHROPIC_API_KEY to be configured."""
import anthropic

from src.llm.base import ChatMessage, LLMClient, LLMResponse, ProviderNotConfiguredError
from src.utils.config import get_settings


class ClaudeClient(LLMClient):
    name = "claude"

    def __init__(self) -> None:
        self.settings = get_settings()

    def is_configured(self) -> bool:
        return bool(self.settings.anthropic_api_key)

    def chat(self, messages: list[ChatMessage], tools: list[dict] | None = None) -> LLMResponse:
        if not self.is_configured():
            raise ProviderNotConfiguredError(
                "Claude is not configured. Set ANTHROPIC_API_KEY in your .env to use this provider."
            )

        client = anthropic.Anthropic(api_key=self.settings.anthropic_api_key)
        system_prompt = "\n".join(m.content for m in messages if m.role == "system")
        chat_messages = [
            {"role": m.role, "content": m.content} for m in messages if m.role in ("user", "assistant")
        ]
        response = client.messages.create(
            model=self.settings.anthropic_model,
            system=system_prompt or anthropic.NOT_GIVEN,
            messages=chat_messages,
            max_tokens=1024,
        )
        content = "".join(block.text for block in response.content if block.type == "text")
        return LLMResponse(content=content, tool_calls=[], raw=response.model_dump())
