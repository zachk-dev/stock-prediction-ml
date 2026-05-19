from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import CORS_ORIGIN_REGEX, CORS_ORIGINS
from app.routers.v1 import instruments, predictions

app = FastAPI(
    title="Stock Prediction API",
    description="FastAPI backend for the analysis UI. Baseline predictors only for now.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_origin_regex=CORS_ORIGIN_REGEX,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(instruments.router)
app.include_router(predictions.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
