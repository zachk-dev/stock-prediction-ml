"""Resolve provider, try live fetch, fall back to mock when configured."""

from __future__ import annotations

import logging
from datetime import date

from app.config import (
    ALPHA_VANTAGE_API_KEY,
    MARKET_DATA_FALLBACK_TO_MOCK,
    MARKET_DATA_PROVIDER,
)
from app.providers.alpha_vantage import AlphaVantageProvider
from app.providers.base import MarketDataProvider
from app.providers.mock import MockProvider
from app.providers.types import OhlcvFetchResult
from app.providers.yahoo import YahooProvider

logger = logging.getLogger(__name__)


def _live_providers() -> list[MarketDataProvider]:
    """Order for auto mode: Yahoo first (no key), then Alpha Vantage if keyed."""
    providers: list[MarketDataProvider] = [YahooProvider()]
    if ALPHA_VANTAGE_API_KEY:
        providers.append(AlphaVantageProvider())
    return providers


def _provider_by_name(name: str) -> MarketDataProvider:
    if name == "mock":
        return MockProvider()
    if name == "yahoo":
        return YahooProvider()
    if name == "alpha_vantage":
        return AlphaVantageProvider()
    raise ValueError(f"Unknown MARKET_DATA_PROVIDER: {name}")


def _attempt_live(
    symbol: str,
    start: date,
    end: date,
    interval: str,
) -> OhlcvFetchResult:
    mode = MARKET_DATA_PROVIDER
    if mode == "mock":
        raise ValueError("mock-only mode")

    if mode == "auto":
        errors: list[str] = []
        for provider in _live_providers():
            try:
                return provider.fetch_ohlcv(symbol, start, end, interval)
            except Exception as exc:  # noqa: BLE001 — collect and try next / fallback
                msg = f"{provider.name}: {exc}"
                logger.warning("Live provider failed (%s)", msg)
                errors.append(msg)
        raise ValueError("; ".join(errors) or "No live providers configured.")

    return _provider_by_name(mode).fetch_ohlcv(symbol, start, end, interval)


def fetch_ohlcv(
    symbol: str,
    start: date,
    end: date,
    interval: str = "1d",
) -> OhlcvFetchResult:
    """
    Fetch OHLCV bars. Uses live provider(s) unless mode is mock; on failure
    returns synthetic data when MARKET_DATA_FALLBACK_TO_MOCK is true.
    """
    sym = symbol.strip().upper()
    if MARKET_DATA_PROVIDER == "mock":
        return MockProvider().fetch_ohlcv(sym, start, end, interval)

    try:
        return _attempt_live(sym, start, end, interval)
    except Exception as exc:
        if not MARKET_DATA_FALLBACK_TO_MOCK:
            raise
        reason = str(exc)
        logger.warning("Falling back to mock data for %s: %s", sym, reason)
        mock = MockProvider().fetch_ohlcv(sym, start, end, interval)
        return OhlcvFetchResult(
            bars=mock.bars,
            symbol=mock.symbol,
            interval=mock.interval,
            source="mock",
            live=False,
            fallback_reason=reason,
        )
