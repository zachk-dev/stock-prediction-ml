"""Alpha Vantage TIME_SERIES_DAILY (requires free API key)."""

from __future__ import annotations

import json
import logging
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timezone

from app.config import ALPHA_VANTAGE_API_KEY
from app.providers.base import MarketDataProvider
from app.providers.types import OhlcvFetchResult

logger = logging.getLogger(__name__)

_BASE = "https://www.alphavantage.co/query"


def _round4(n: float) -> float:
    return round(float(n), 4)


class AlphaVantageProvider(MarketDataProvider):
    name = "alpha_vantage"

    def __init__(self, api_key: str | None = None) -> None:
        self._api_key = api_key or ALPHA_VANTAGE_API_KEY
        if not self._api_key:
            raise ValueError("ALPHA_VANTAGE_API_KEY is not set.")

    def fetch_ohlcv(
        self,
        symbol: str,
        start: date,
        end: date,
        interval: str,
    ) -> OhlcvFetchResult:
        if interval != "1d":
            raise ValueError("Only interval=1d is supported for Alpha Vantage.")

        sym = symbol.upper()
        params = urllib.parse.urlencode(
            {
                "function": "TIME_SERIES_DAILY",
                "symbol": sym,
                "outputsize": "full",
                "apikey": self._api_key,
            }
        )
        url = f"{_BASE}?{params}"
        logger.info("Fetching Alpha Vantage OHLCV for %s", sym)

        try:
            with urllib.request.urlopen(url, timeout=30) as resp:
                payload = json.loads(resp.read().decode())
        except urllib.error.URLError as exc:
            raise ValueError(f"Alpha Vantage request failed: {exc}") from exc

        if "Error Message" in payload:
            raise ValueError(payload["Error Message"])
        if "Note" in payload:
            raise ValueError(payload["Note"])
        if "Information" in payload:
            raise ValueError(payload["Information"])

        series = payload.get("Time Series (Daily)")
        if not series:
            raise ValueError(f"No time series in Alpha Vantage response for {sym}.")

        bars: list[dict] = []
        for day_str, row in series.items():
            day = date.fromisoformat(day_str)
            if day < start or day > end:
                continue
            dt = datetime(day.year, day.month, day.day, tzinfo=timezone.utc)
            bars.append(
                {
                    "t": dt.strftime("%Y-%m-%dT%H:%M:%S.000Z"),
                    "o": _round4(row["1. open"]),
                    "h": _round4(row["2. high"]),
                    "l": _round4(row["3. low"]),
                    "c": _round4(row["4. close"]),
                    "v": int(float(row["5. volume"])),
                }
            )

        bars.sort(key=lambda b: b["t"])
        if not bars:
            raise ValueError(f"No Alpha Vantage bars for {sym} in {start}..{end}.")

        return OhlcvFetchResult(
            bars=bars,
            symbol=sym,
            interval="1d",
            source=self.name,
            live=True,
        )
