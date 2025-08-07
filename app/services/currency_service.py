import httpx
from typing import Optional
from app.core.redis_client import RedisCache
from app.core.config import settings


class CurrencyService:
    """Сервис для работы с курсами валют"""

    def __init__(self):
        self.cache = RedisCache()
        self.api_url = settings.CURRENCY_API_URL
        self.cache_ttl = settings.CURRENCY_CACHE_TTL

    def get_usd_rate(self) -> float:
        """Получение курса доллара к рублю"""
        cache_key = "usd_rate"

        cached_rate = self.cache.get(cache_key)
        if cached_rate:
            return float(cached_rate)

        rate = self._fetch_usd_rate()
        if rate:
            self.cache.set(cache_key, rate, self.cache_ttl)
            return rate

        return 75.0

    def _fetch_usd_rate(self) -> Optional[float]:
        """Получение курса доллара с внешнего API"""
        try:
            with httpx.Client(timeout=10.0) as client:
                response = client.get(self.api_url)
                response.raise_for_status()

                data = response.json()
                usd_rate = data.get("Valute", {}).get("USD", {}).get("Value")

                if usd_rate:
                    return float(usd_rate)
                return None

        except Exception as e:
            print(f"Ошибка получения курса доллара: {e}")
            return None

    def refresh_usd_rate(self) -> bool:
        """Принудительное обновление курса доллара"""
        rate = self._fetch_usd_rate()
        if rate:
            cache_key = "usd_rate"
            self.cache.set(cache_key, rate, self.cache_ttl)
            return True
        return False
