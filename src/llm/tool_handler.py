"""Tool/function definitions (OpenAI-compatible schema, also understood by Ollama) and dispatch."""
from src.data.loader import search_documents

# Simulated HR system record store, standing in for a real HR API integration.
_LEAVE_BALANCES = {
    "EMP001": 12,
    "EMP002": 8,
    "EMP003": 20,
}

TOOLS: list[dict] = [
    {
        "type": "function",
        "function": {
            "name": "search_knowledge_base",
            "description": "Search internal HR/IT/Travel policy documents and FAQs for relevant information.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "The search query"},
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_leave_balance",
            "description": "Look up an employee's remaining annual leave balance.",
            "parameters": {
                "type": "object",
                "properties": {
                    "employee_id": {"type": "string", "description": "Employee ID, e.g. EMP001"},
                },
                "required": ["employee_id"],
            },
        },
    },
]


def call_tool(name: str, arguments: dict) -> dict:
    if name == "search_knowledge_base":
        return {"results": search_documents(arguments.get("query", ""))}

    if name == "get_leave_balance":
        employee_id = arguments.get("employee_id", "")
        if employee_id not in _LEAVE_BALANCES:
            return {"tool": "leave_balance", "employee_id": employee_id, "error": "employee not found"}
        return {
            "tool": "leave_balance",
            "employee_id": employee_id,
            "remaining_leave": _LEAVE_BALANCES[employee_id],
        }

    return {"error": f"Unknown tool '{name}'"}
