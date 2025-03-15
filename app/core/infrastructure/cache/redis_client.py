import json
from typing import Any, Optional
from redis import Redis
from app.core.infrastructure.config.settings import get_settings

settings = get_settings()

class RedisClient:
    """
      Singleton Redis client to ensure a single connection pool is used
      throughout the application.
      """
    _instance = None

    @classmethod
    def get_instance(cls) -> Redis:
        """
        Returns a singleton instance of Redis client.
        Creates a new connection if one doesn't exist.

        Returns:
            Redis: Configured Redis client instance
        """
        if cls._instance is None:
            cls._instance = Redis.from_url(
                settings.REDIS_URL,
                decode_responses=True
            )
        return cls._instance