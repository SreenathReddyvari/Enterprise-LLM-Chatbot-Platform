"""MongoDB access layer. Falls back to mongomock (in-memory) when USE_MOCK_DB=true
or the real MongoDB instance is unreachable, so the app runs with zero setup locally."""
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

from src.utils.config import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)

_client = None
_db = None


def get_db():
    global _client, _db
    if _db is not None:
        return _db

    settings = get_settings()

    if not settings.use_mock_db:
        try:
            _client = MongoClient(settings.mongo_uri, serverSelectionTimeoutMS=2000)
            _client.admin.command("ping")
            _db = _client[settings.mongo_db_name]
            logger.info("Connected to real MongoDB at %s", settings.mongo_uri)
            return _db
        except ConnectionFailure:
            logger.warning("MongoDB unreachable at %s, falling back to mongomock", settings.mongo_uri)

    import mongomock

    _client = mongomock.MongoClient()
    _db = _client[settings.mongo_db_name]
    logger.info("Using mongomock in-memory database")
    return _db


def get_conversations_collection():
    return get_db()["conversations"]
