from functools import lru_cache
from pathlib import Path

from pydantic import Field, AliasChoices

from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict
)


BASE_DIR = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):

    # Groq Configuration
    GROQ_API_KEY: str

    GROQ_MODEL: str = "llama-3.3-70b-versatile"

    # External API Configuration
    TAVILY_API_KEY: str

    AVIATIONSTACK_API_KEY: str = Field(
        validation_alias=AliasChoices(
            "AVIATIONSTACK_API_KEY",
            "AVIATION_API_KEY"
        )
    )

    # Database Configuration
    DATABASE_URL: str

    # LangSmith Configuration
    LANGSMITH_TRACING: bool = True

    LANGSMITH_PROJECT: str = "travel-agent"

    LANGSMITH_ENDPOINT: str = (
        "https://api.smith.langchain.com"
    )

    LANGSMITH_API_KEY: str | None = None

    # Logging Configuration
    LOG_LEVEL: str = "INFO"

    # Research Configuration
    RESEARCH_TIMEOUT: int = Field(
        default=30,
        gt=0
    )

    MAX_CONCURRENT_REQUESTS: int = Field(
        default=4,
        gt=0
    )

    # Cache Configuration
    RESEARCH_CACHE_TTL: int = Field(
        default=86400,
        gt=0
    )

    RESEARCH_CACHE_SIZE: int = Field(
        default=1000,
        gt=0
    )

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        hide_input_in_errors=True
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:

    return Settings()