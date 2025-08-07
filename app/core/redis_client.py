import redis
import json
from typing import Optional, Any
from app.core.config import settings

redis_client = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)


class RedisCache:
    """Класс для работы с кэшем Redis"""

    @staticmethod
    def set(key: str, value: Any, ttl: int = None) -> bool:
        """Установка значения в кэш"""
        try:
            if isinstance(value, (dict, list)):
                value = json.dumps(value)
            return redis_client.set(key, value, ex=ttl)
        except Exception as e:
            print(f"Ошибка записи в Redis: {e}")
            return False

    @staticmethod
    def get(key: str) -> Optional[Any]:
        """Получение значения из кэша"""
        try:
            value = redis_client.get(key)
            if value:
                try:
                    return json.loads(value)
                except json.JSONDecodeError:
                    return value
            return None
        except Exception as e:
            print(f"Ошибка чтения из Redis: {e}")
            return None

    @staticmethod
    def delete(key: str) -> bool:
        """Удаление значения из кэша"""
        try:
            return bool(redis_client.delete(key))
        except Exception as e:
            print(f"Ошибка удаления из Redis: {e}")
            return False

    @staticmethod
    def exists(key: str) -> bool:
        """Проверка существования ключа"""
        try:
            return bool(redis_client.exists(key))
        except Exception as e:
            print(f"Ошибка проверки ключа в Redis: {e}")
            return False
