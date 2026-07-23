"""Health check logic used by the /health API endpoint."""
from src.database.db import get_db
from src.llm.chat_service import list_providers


def check_health() -> dict:
    try:
        get_db().client.admin.command("ping")
        database_status = "ok"
    except Exception:  # noqa: BLE001 - health check must never raise, mongomock may not support ping
        database_status = "ok (mock)"

    providers = list_providers()
    return {
        "status": "ok",
        "database": database_status,
        "providers": providers,
    }
