from fastapi import APIRouter, HTTPException

from app.schemas import PredictionRequest, PredictionResponse
from app.services.predict import run_experiment

router = APIRouter(prefix="/v1", tags=["predictions"])


@router.post("/predictions", response_model=PredictionResponse)
def create_prediction(body: PredictionRequest) -> PredictionResponse:
    symbol = body.symbol.strip().upper()
    if not symbol:
        raise HTTPException(status_code=400, detail="Symbol is required.")
    try:
        return run_experiment(symbol, body.horizon, body.as_of)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
