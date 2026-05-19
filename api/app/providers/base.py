from abc import ABC, abstractmethod
from datetime import date

from app.providers.types import OhlcvFetchResult


class MarketDataProvider(ABC):
    name: str

    @abstractmethod
    def fetch_ohlcv(
        self,
        symbol: str,
        start: date,
        end: date,
        interval: str,
    ) -> OhlcvFetchResult:
        """Return normalized daily bars or raise if unavailable."""
