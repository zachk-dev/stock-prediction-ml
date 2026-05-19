from datetime import date

from app.providers.base import MarketDataProvider
from app.providers.types import OhlcvFetchResult
from app.services.mock_series import generate_mock_ohlcv


class MockProvider(MarketDataProvider):
    name = "mock"

    def fetch_ohlcv(
        self,
        symbol: str,
        start: date,
        end: date,
        interval: str,
    ) -> OhlcvFetchResult:
        bars = generate_mock_ohlcv(symbol, start, end, interval)
        return OhlcvFetchResult(
            bars=bars,
            symbol=symbol.upper(),
            interval="1d" if interval != "1d" else interval,
            source=self.name,
            live=False,
        )
