from typing import Literal

from pydantic import BaseModel, Field


class OhlcvBar(BaseModel):
    t: str
    o: float
    h: float
    l: float
    c: float
    v: int


class DataSourceMeta(BaseModel):
    source: str = Field(
        description="Provider id: yahoo, alpha_vantage, or mock",
    )
    live: bool = Field(description="True when bars came from a market API")
    fallback_reason: str | None = Field(
        default=None,
        description="Set when live fetch failed and mock data was used",
    )


class OhlcvResponse(BaseModel):
    symbol: str
    interval: str
    bars: list[OhlcvBar]
    meta: DataSourceMeta


class PredictionRequest(BaseModel):
    symbol: str = Field(..., min_length=1, max_length=16)
    horizon: Literal["short", "long"] = "short"
    as_of: str = Field(..., description="YYYY-MM-DD cutoff for features")


class Forecast(BaseModel):
    next_close: float
    change_pct: float


class ModelInfo(BaseModel):
    id: str
    version: str


class PredictionInputs(BaseModel):
    last_bar_time: str


class PredictionResponse(BaseModel):
    symbol: str
    horizon: Literal["short", "long"]
    as_of: str
    forecast: Forecast
    model: ModelInfo
    inputs: PredictionInputs
