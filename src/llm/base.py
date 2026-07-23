"""Shared types and the common interface every LLM provider client implements."""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Literal

Role = Literal["system", "user", "assistant", "tool"]


@dataclass
class ChatMessage:
    role: Role
    content: str
    tool_call_id: str | None = None
    name: str | None = None


@dataclass
class ToolCall:
    id: str
    name: str
    arguments: dict[str, Any]


@dataclass
class LLMResponse:
    content: str
    tool_calls: list[ToolCall] = field(default_factory=list)
    raw: dict[str, Any] = field(default_factory=dict)


class ProviderNotConfiguredError(RuntimeError):
    """Raised when a provider is selected but has no API key / is unreachable."""


class LLMClient(ABC):
    name: str

    @abstractmethod
    def is_configured(self) -> bool:
        """Whether this provider has the credentials/connection it needs to run."""

    @abstractmethod
    def chat(
        self,
        messages: list[ChatMessage],
        tools: list[dict] | None = None,
    ) -> LLMResponse:
        """Send a chat request and return the model's response, including any tool calls."""
