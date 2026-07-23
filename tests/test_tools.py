from src.llm.tool_handler import call_tool


def test_get_leave_balance_known_employee():
    result = call_tool("get_leave_balance", {"employee_id": "EMP001"})
    assert result == {"tool": "leave_balance", "employee_id": "EMP001", "remaining_leave": 12}


def test_get_leave_balance_unknown_employee():
    result = call_tool("get_leave_balance", {"employee_id": "EMP999"})
    assert result["error"] == "employee not found"


def test_search_knowledge_base_finds_leave_policy():
    result = call_tool("search_knowledge_base", {"query": "leave policy"})
    assert result["results"]
    assert any("leave" in r["content"].lower() for r in result["results"])


def test_unknown_tool_returns_error():
    result = call_tool("does_not_exist", {})
    assert "error" in result
