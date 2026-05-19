"""Yahoo Finance via yfinance (unofficial; no API key)."""

from __future__ import annotations

import logging
from datetime import date, timedelta

import pandas as pd
import yfinance as yf

from app.providers.base import MarketDataProvider
from app.providers.types import OhlcvFetchResult

logger = logging.getLogger(__name__)


def _round4(n: float) -> float:
    return round(float(n), 4)


def _frame_to_bars(df: pd.DataFrame) -> list[dict]:
    if df.empty:
        return []

    frame = df.copy()
    if isinstance(frame.columns, pd.MultiIndex):
        frame.columns = frame.columns.get_level_values(0)

    frame = frame.rename(
        columns={
            "Open": "o",
            "High": "h",
            "Low": "l",
            "Close": "c",
            "Volume": "v",
        }
    )
    required = {"o", "h", "l", "c", "v"}
    if not required.issubset(set(frame.columns)):
        raise ValueError(f"Unexpected columns from provider: {list(frame.columns)}")

    bars: list[dict] = []
    for idx, row in frame.iterrows():
        ts = pd.Timestamp(idx)
        if ts.tzinfo is None:
            ts = ts.tz_localize("UTC")
        else:
            ts = ts.tz_convert("UTC")
        bars.append(
            {
                "t": ts.strftime("%Y-%m-%dT%H:%M:%S.000Z"),
                "o": _round4(row["o"]),
                "h": _round4(row["h"]),
                "l": _round4(row["l"]),
                "c": _round4(row["c"]),
                "v": int(row["v"]) if pd.notna(row["v"]) else 0,
            }
        )
    return bars


class YahooProvider(MarketDataProvider):
    name = "yahoo"

    def fetch_ohlcv(
        self,
        symbol: str,
        start: date,
        end: date,
        interval: str,
    ) -> OhlcvFetchResult:
        if interval != "1d":
            raise ValueError("Only interval=1d is supported for Yahoo provider.")

        sym = symbol.upper()
        # yfinance end is exclusive; add one day so the user's end date is included.
        end_exclusive = end + timedelta(days=1)
        logger.info("Fetching Yahoo OHLCV for %s %s..%s", sym, start, end)

        ticker = yf.Ticker(sym)
        df = ticker.history(
            start=start.isoformat(),
            end=end_exclusive.isoformat(),
            interval="1d",
            auto_adjust=True,
            actions=False,
        )

        bars = _frame_to_bars(df)
        if not bars:
            raise ValueError(f"No Yahoo data returned for {sym} in range.")

        return OhlcvFetchResult(
            bars=bars,
            symbol=sym,
            interval="1d",
            source=self.name,
            live=True,
        )
