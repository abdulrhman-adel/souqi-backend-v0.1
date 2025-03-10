from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    PROJECT_NAME: str
    PROJECT_VERSION: str
    DEBUG: bool = False
    Environment: str
    BASE_DOMAIN: str

    # CORS
    ALLOWED_HOSTS: list[str] = []
    CORS_ALLOW_ORIGINS: list[str] = []
    CORS_ALLOW_METHODS: list[str] = []
    CORS_ALLOW_HEADERS: list[str] = []
    CORS_ALLOW_CREDENTIALS: bool = False
    CORS_EXPOSE_HEADERS: list[str] = []
    CORS_MAX_AGE: int = 600

    # Database
    DATABASE_URL: str

    class Config:
        env_file = '.env'
        extra = "ignore"
        case_sensitive = True

settings = Settings()