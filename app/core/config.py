from pydantic_settings import BaseSettings
from pydantic import ConfigDict


class Settings(BaseSettings):
    """Настройки приложения"""

    DATABASE_URL: str

    REDIS_URL: str

    CELERY_BROKER_URL: str
    CELERY_RESULT_BACKEND: str

    API_V1_STR: str
    PROJECT_NAME: str

    SESSION_SECRET_KEY: str
    SESSION_EXPIRE_MINUTES: int

    CURRENCY_API_URL: str
    CURRENCY_CACHE_TTL: int

    DELIVERY_WEIGHT_MULTIPLIER: float
    DELIVERY_VALUE_MULTIPLIER: float

    model_config = ConfigDict(env_file=".env")


settings = Settings()
