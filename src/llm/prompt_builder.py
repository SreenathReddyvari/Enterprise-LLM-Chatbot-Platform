"""Prompt templates, few-shot examples, and prompt chaining used before calling an LLM."""
from src.llm.base import ChatMessage

SYSTEM_PROMPT = """You are the Enterprise Assistant, a helpful AI chatbot for company employees.
Answer questions about HR, IT, and travel policy clearly and concisely.
If the user asks about their personal data (e.g. leave balance), use the available tools instead of guessing.
If you don't know the answer, say so rather than making one up."""

FEW_SHOT_EXAMPLES: list[ChatMessage] = [
    ChatMessage(role="user", content="How many leave days do I get?"),
    ChatMessage(role="assistant", content="Employees are entitled to 20 annual leave days per year."),
    ChatMessage(role="user", content="How do I reset my password?"),
    ChatMessage(role="assistant", content="You can reset your password via the Service Desk portal."),
]


def build_messages(
    user_query: str,
    history: list[ChatMessage] | None = None,
    include_few_shot: bool = True,
) -> list[ChatMessage]:
    """Chains system prompt -> few-shot examples -> prior turns -> the new user query."""
    messages: list[ChatMessage] = [ChatMessage(role="system", content=SYSTEM_PROMPT)]
    if include_few_shot:
        messages.extend(FEW_SHOT_EXAMPLES)
    if history:
        messages.extend(history)
    messages.append(ChatMessage(role="user", content=user_query))
    return messages


def build_summary_prompt(text: str, bullet_points: int = 5) -> str:
    """Prompt-chaining helper: turn a document into a follow-up summarization prompt."""
    return f"Summarize the following in {bullet_points} bullet points:\n\n{text}"
