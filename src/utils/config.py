"""Centralized application configuration loaded from environment variables / .env."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # App
    app_name: str = "Enterprise LLM Chatbot Platform"
    api_host: str = "0.0.0.0"
    api_port: int = 8060
    log_level: str = "INFO"

    # Database
    mongo_uri: str = "mongodb://localhost:27020"
    mongo_db_name: str = "enterprise_llm_chatbot"
    use_mock_db: bool = True

    # LLM providers
    default_provider: str = "ollama"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2:3b"

    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    gemini_api_key: str = ""
    gemini_model: str = "gemini-1.5-flash"

    anthropic_api_key: str = ""
    anthropic_model: str = "claude-3-5-sonnet-latest"

    # Knowledge base
    knowledge_base_path: str = "data/raw/knowledge_base.csv"
    faq_path: str = "data/raw/faq.csv"


@lru_cache
def get_settings() -> Settings:
    return Settings()
