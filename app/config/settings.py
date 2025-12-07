from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings"""

    # Application
    APP_NAME: str = "Indeed Data Collection Service"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # Indeed API
    INDEED_API_KEY: Optional[str] = None
    INDEED_API_URL: str = "https://api.indeed.com/ads/apisearch"
    INDEED_PUBLISHER_ID: Optional[str] = None

    # Database
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/indeed_jobs"
    DB_POOL_SIZE: int = 5
    DB_MAX_OVERFLOW: int = 10

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"

    # Data Collection
    COLLECTION_INTERVAL_HOURS: int = 24
    MAX_RESULTS_PER_REQUEST: int = 100
    DEFAULT_LOCATION: str = "United States"

    # Logging
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
