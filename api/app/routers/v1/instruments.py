from fastapi import APIRouter, HTTPException, Query

from app.providers import fetch_ohlcv
from app.schemas import DataSourceMeta, OhlcvBar, OhlcvResponse
from app.services.mock_series import default_date_range, parse_iso_date

router = APIRouter(prefix="/v1/instruments", tags=["instruments"])


@router.get("/{symbol}/ohlcv", response_model=OhlcvResponse)
def get_ohlcv(
    symbol: str,
    interval: str = Query("1d"),
    start: str | None = Query(None),
    end: str | None = Query(None),
) -> OhlcvResponse:
    sym = symbol.strip().upper()
    if not sym:
        raise HTTPException(status_code=400, detail="Symbol is required.")

    default_start, default_end = default_date_range()
    start_d = parse_iso_date(start or default_start)
    end_d = parse_iso_date(end or default_end)
    if start_d > end_d:
        raise HTTPException(status_code=400, detail="start must be on or before end.")

    try:
        result = fetch_ohlcv(sym, start_d, end_d, interval)
    except ValueError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    resolved_interval = "1d" if interval != "1d" else interval
    return OhlcvResponse(
        symbol=result.symbol,
        interval=resolved_interval,
        bars=[OhlcvBar(**b) for b in result.bars],
        meta=DataSourceMeta(
            source=result.source,
            live=result.live,
            fallback_reason=result.fallback_reason,
        ),
    )
