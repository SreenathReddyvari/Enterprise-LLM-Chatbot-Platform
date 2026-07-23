"""Orchestrates prompt building, provider selection, the tool-calling loop, and persistence."""
from src.database.db import get_conversations_collection
from src.llm.base import ChatMessage, LLMClient
from src.llm.claude_client import ClaudeClient
from src.llm.gemini_client import GeminiClient
from src.llm.ollama_client import OllamaClient
from src.llm.openai_client import OpenAIClient
from src.llm.prompt_builder import build_messages
from src.llm.tool_handler import TOOLS, call_tool
from src.utils.helper import new_session_id, utc_now
from src.utils.logger import get_logger

logger = get_logger(__name__)

_PROVIDERS: dict[str, type[LLMClient]] = {
    "ollama": OllamaClient,
    "openai": OpenAIClient,
    "gemini": GeminiClient,
    "claude": ClaudeClient,
}

MAX_TOOL_HOPS = 3


def list_providers() -> list[dict]:
    providers = []
    for name, cls in _PROVIDERS.items():
        client = cls()
        providers.append({"name": name, "configured": client.is_configured()})
    return providers


def get_client(provider: str) -> LLMClient:
    if provider not in _PROVIDERS:
        raise ValueError(f"Unknown provider '{provider}'. Choose from: {list(_PROVIDERS)}")
    return _PROVIDERS[provider]()


def get_history(session_id: str) -> list[ChatMessage]:
    collection = get_conversations_collection()
    turns = collection.find({"session_id": session_id}).sort("created_at", 1)
    history: list[ChatMessage] = []
    for turn in turns:
        history.append(ChatMessage(role="user", content=turn["query"]))
        history.append(ChatMessage(role="assistant", content=turn["answer"]))
    return history


def send_message(
    query: str,
    provider: str = "ollama",
    session_id: str | None = None,
) -> dict:
    session_id = session_id or new_session_id()
    client = get_client(provider)

    history = get_history(session_id)
    messages = build_messages(query, history=history)

    tool_calls_made: list[dict] = []
    used_knowledge_base = False

    for _ in range(MAX_TOOL_HOPS):
        response = client.chat(messages, tools=TOOLS)

        if not response.tool_calls:
            break

        messages.append(ChatMessage(role="assistant", content=response.content))
        for tool_call in response.tool_calls:
            result = call_tool(tool_call.name, tool_call.arguments)
            tool_calls_made.append({"tool": tool_call.name, "arguments": tool_call.arguments, "result": result})
            if tool_call.name == "search_knowledge_base":
                used_knowledge_base = True
            messages.append(
                ChatMessage(role="tool", name=tool_call.name, content=str(result))
            )
    else:
        response = client.chat(messages)

    structured = {
        "session_id": session_id,
        "provider": provider,
        "answer": response.content,
        "source": "knowledge_base" if used_knowledge_base else "llm",
        "confidence": 0.95 if used_knowledge_base else 0.75,
        "tool_calls": tool_calls_made,
    }

    get_conversations_collection().insert_one(
        {
            "session_id": session_id,
            "provider": provider,
            "query": query,
            "answer": response.content,
            "tool_calls": tool_calls_made,
            "created_at": utc_now(),
        }
    )

    return structured


def export_history(session_id: str) -> list[dict]:
    collection = get_conversations_collection()
    turns = collection.find({"session_id": session_id}, {"_id": 0}).sort("created_at", 1)
    return list(turns)
