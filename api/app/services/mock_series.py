"""Synthetic OHLCV bars for local testing (not real market data)."""

from __future__ import annotations

import math
from datetime import date, datetime, timedelta, timezone


def _symbol_seed(symbol: str) -> float:
    h = 0
    for ch in symbol:
        h = (h * 31 + ord(ch)) & 0xFFFFFFFF
    return h / 0xFFFFFFFF


def _round4(n: float) -> float:
    return round(n, 4)


def parse_iso_date(value: str | None) -> date:
    if not value:
        return datetime.now(timezone.utc).date()
    try:
        return date.fromisoformat(value[:10])
    except ValueError:
        return datetime.now(timezone.utc).date()


def default_date_range() -> tuple[str, str]:
    end = datetime.now(timezone.utc).date()
    start = end - timedelta(days=90)
    return start.isoformat(), end.isoformat()


def generate_mock_ohlcv(
    symbol: str,
    start: date,
    end: date,
    interval: str = "1d",
) -> list[dict]:
    if interval != "1d":
        interval = "1d"

    bars: list[dict] = []
    seed = _symbol_seed(symbol.upper())
    price = 40.0 + seed * 120.0
    cursor = start
    i = 0

    while cursor <= end:
        if cursor.weekday() < 5:
            wave = math.sin(i / 8 + seed * 10) * 0.012
            noise = (((i * 17 + seed * 1000) % 100) / 100 - 0.5) * 0.008
            daily_return = wave + noise
            o = price
            c = max(0.01, o * (1 + daily_return))
            h = max(o, c) * (1 + 0.003 + seed * 0.002)
            l = min(o, c) * (1 - 0.003 - seed * 0.002)
            v = int(round(1e6 + seed * 5e5 + i * 1e3))
            dt = datetime(cursor.year, cursor.month, cursor.day, tzinfo=timezone.utc)
            bars.append(
                {
                    "t": dt.isoformat().replace("+00:00", "Z"),
                    "o": _round4(o),
                    "h": _round4(h),
                    "l": _round4(l),
                    "c": _round4(c),
                    "v": v,
                }
            )
            price = c
            i += 1
        cursor += timedelta(days=1)

    return bars
