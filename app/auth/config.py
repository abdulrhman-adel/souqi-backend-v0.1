from pydantic_settings import BaseSettings


class AuthSettings(BaseSettings):
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int
    REFRESH_TOKEN_EXPIRE_MINUTES: int
    ACCESS_TOKEN_HEADERS: str

    PASSWORD_HASHING_ALGORITHM: str

    VERIFICATION_TOKEN_MAX_ATTEMPTS: int
    VERIFICATION_TOKEN_COOLDOWN_PERIOD: int
    VERIFICATION_TOKEN_EXPIRE_MINUTES: int

    class Config:
        env_file = ".env"
        extra = "ignore"
        case_sensitive = True
        env_file_encoding = "utf-8"
        env_prefix = "AUTH_"


auth_config = AuthSettings()
