"""Provider tests (no network required)."""

from datetime import date
from unittest.mock import patch

from app.providers.market_data import fetch_ohlcv
from app.providers.mock import MockProvider


def test_mock_provider_returns_bars():
    result = MockProvider().fetch_ohlcv(
        "AAPL",
        date(2026, 1, 1),
        date(2026, 3, 1),
        "1d",
    )
    assert result.live is False
    assert result.source == "mock"
    assert len(result.bars) > 0


def test_fallback_to_mock_when_live_fails():
    with (
        patch("app.providers.market_data.MARKET_DATA_PROVIDER", "auto"),
        patch("app.providers.market_data.MARKET_DATA_FALLBACK_TO_MOCK", True),
        patch("app.providers.market_data._attempt_live") as attempt,
    ):
        attempt.side_effect = ValueError("yahoo: timeout")
        result = fetch_ohlcv("AAPL", date(2026, 1, 1), date(2026, 3, 1))
    assert result.live is False
    assert result.source == "mock"
    assert "yahoo" in (result.fallback_reason or "")
