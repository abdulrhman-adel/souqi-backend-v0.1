from typing import Any, Optional, TypeVar, Generic, Type
from pydantic import BaseModel
import json
from .redis_client import RedisClient

T = TypeVar('T', bound=BaseModel)

class CacheService(Generic[T]):
    """
    Generic cache service that handles serialization and deserialization
    of Pydantic models to and from Redis.
    """
    def __init__(self, prefix: str, model_class: Type[T]):
        self.prefix = prefix    # Namespace prefix for all cache keys (e.g., 'tenant', 'user')
        self.redis = RedisClient.get_instance()
        self.model_class = model_class  # Pydantic model class for serialization/deserialization


    def get_key(self, key: str) -> str:
        """
        Generate a namespaced Redis key.
        Args:
            key: The unique identifier
        Returns:
            str: Namespaced key in format "prefix:key"
        """
        return f"{self.prefix}:{key}"

    async def get(self, key: str) -> Optional[T]:
        """
        Retrieve and deserialize an object from cache.

        Args:
            key: The unique identifier

        Returns:
            Optional[T]: Deserialized model instance or None if not found
        """
        data = self.redis.get(self.get_key(key))
        if data:
            return self.model_class.model_validate_json(data)
        return None

    async def set(self, key: str, value: T, expiry: int = 3600) -> bool:
        """
        Serialize and store an object in cache with expiration.

        Args:
            key: The unique identifier
            value: Pydantic model instance to cache
            expiry: Time to live in seconds (default: 1 hour)

        Returns:
            bool: Success status
        """
        return self.redis.setex(
            self.get_key(key),
            expiry,
            value.model_dump_json()
        )