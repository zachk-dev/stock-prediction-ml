from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class OhlcvFetchResult:
    bars: list[dict]
    symbol: str
    interval: str
    source: str
    live: bool
    fallback_reason: str | None = None


BarDict = dict  # keys: t, o, h, l, c, v
