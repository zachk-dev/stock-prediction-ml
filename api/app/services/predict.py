"""
Placeholder "ML" for testing.

Real ML later = train a model offline, save weights, load here and call `.predict()`.
For now we use Pandas to compute a few numbers from price history (moving average,
recent return) and return a forecast. Same shape the UI already expects.
"""

from __future__ import annotations

from datetime import timedelta
from typing import Literal

import pandas as pd

from app.providers import fetch_ohlcv
from app.schemas import Forecast, ModelInfo, PredictionInputs, PredictionResponse
from app.services.mock_series import parse_iso_date


def _bars_to_frame(bars: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(bars)
    df["t"] = pd.to_datetime(df["t"], utc=True)
    df = df.sort_values("t").reset_index(drop=True)
    return df


def run_experiment(
    symbol: str,
    horizon: Literal["short", "long"],
    as_of: str,
) -> PredictionResponse:
    as_of_date = parse_iso_date(as_of)
    # Look back ~1 year of mock history so short/long windows have enough rows.
    start = as_of_date - timedelta(days=365)
    fetched = fetch_ohlcv(symbol, start, as_of_date, "1d")
    bars = fetched.bars
    if not bars:
        raise ValueError("No price history for this symbol and date range.")

    df = _bars_to_frame(bars)
    last_close = float(df["c"].iloc[-1])
    last_bar_time = df["t"].iloc[-1].strftime("%Y-%m-%dT%H:%M:%S.000Z")

    # Simple features (this is where real feature engineering would go).
    returns = df["c"].pct_change()
    short_window = 5 if horizon == "short" else 20
    momentum = float(returns.tail(short_window).mean())
    if pd.isna(momentum):
        momentum = 0.0

    ma_window = 10 if horizon == "short" else 30
    ma = float(df["c"].tail(ma_window).mean())
    drift = (last_close - ma) / ma if ma else 0.0

    # Blend momentum + mean-reversion drift; scale by horizon (toy rule, not alpha).
    horizon_scale = 1.0 if horizon == "short" else 1.6
    expected_return = horizon_scale * (0.6 * momentum + 0.4 * drift)
    next_close = round(last_close * (1 + expected_return), 4)
    change_pct = round(((next_close - last_close) / last_close) * 100, 4)

    model_id = "baseline_short" if horizon == "short" else "baseline_long"

    return PredictionResponse(
        symbol=symbol.upper(),
        horizon=horizon,
        as_of=as_of_date.isoformat(),
        forecast=Forecast(next_close=next_close, change_pct=change_pct),
        model=ModelInfo(id=model_id, version="0.1-baseline"),
        inputs=PredictionInputs(last_bar_time=last_bar_time),
    )
