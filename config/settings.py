from functools import lru_cache

from pydantic_settings import (
    BaseSettings,SettingsConfigDict
)

class Settings(BaseSettings):

    GROQ_API_KEY: str
    GROQ_MODEL: str

    TAVILY_API_KEY: str

    AVIATIONSTACK_API_KEY: str

    DATABASE_URL: str

    LOG_LEVEL: str = "INFO"

    RESEARCH_TIMEOUT: int = 30

    MAX_CONCURRENT_REQUESTS: int = 4

    RESEARCH_CACHE_TTL: int = 86400

    RESEARCH_CACHE_SIZE: int = 1000

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )
    
@lru_cache(maxsize=1)
def get_settings() -> Settings:

    return Settings()    