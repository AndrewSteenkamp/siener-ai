"""Siener AI Configuration."""

from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from .env file."""

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[2] / ".env",
        env_file_encoding="utf-8",
    )

    # LLM
    ai_provider: str = "deepseek"
    llm_provider: str = "deepseek"
    deep_think_llm: str = "deepseek-chat"
    quick_think_llm: str = "deepseek-chat"
    openai_api_key: str = ""
    deepseek_api_key: str = ""
    google_api_key: str = ""
    gemini_api_key: str = ""
    anthropic_api_key: str = ""

    # Data APIs
    alpha_vantage_api_key: str = ""
    tavily_api_key: str = ""
    firecrawl_api_key: str = ""
    apify_token: str = ""

    # Database
    database_url: str = "postgresql+asyncpg://siener:siener@localhost:5432/siener"
    redis_url: str = "redis://localhost:6379/0"

    # Data cache
    data_cache_dir: str = str(Path(__file__).resolve().parents[2] / "data_cache")
    results_dir: str = str(Path(__file__).resolve().parents[2] / "results")

    # Business
    stripe_secret_key: str = ""
    yoco_api_key: str = ""
    buffer_api: str = ""

    # Feature flags
    debug: bool = False
    backtest_mode: bool = False


settings = Settings()
