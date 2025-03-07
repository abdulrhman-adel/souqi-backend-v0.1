# app/auth/config.py
from pydantic_settings import BaseSettings


class AuthSettings(BaseSettings):
   JWT_SECRET_KEY: str
   JWT_ALGORITHM: str
   ACCESS_TOKEN_EXPIRE_MINUTES: int
   REFRESH_TOKEN_EXPIRE_MINUTES: int
   PASSWORD_HASHING_ALGORITHM: str
   ACCESS_TOKEN_HEADERS: str

   class Config:
      env_file = '.env'
      extra = "ignore"
      case_sensitive = True
      env_file_encoding = 'utf-8'
      env_prefix = "AUTH_"



auth_config = AuthSettings()
