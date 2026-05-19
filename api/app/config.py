import os

_cors = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:3000,http://127.0.0.1:3000",
)
CORS_ORIGINS: list[str] = [o.strip() for o in _cors.split(",") if o.strip()]

# Optional regex for preview URLs, e.g. https://.*\.vercel\.app
_cors_regex = os.getenv("CORS_ORIGIN_REGEX", "").strip()
CORS_ORIGIN_REGEX: str | None = _cors_regex or None

# auto | yahoo | alpha_vantage | mock
MARKET_DATA_PROVIDER: str = os.getenv("MARKET_DATA_PROVIDER", "auto").strip().lower()

# When true, failed live fetches return synthetic bars instead of HTTP 502.
MARKET_DATA_FALLBACK_TO_MOCK: bool = os.getenv(
    "MARKET_DATA_FALLBACK_TO_MOCK", "true"
).strip().lower() in ("1", "true", "yes")

ALPHA_VANTAGE_API_KEY: str | None = os.getenv("ALPHA_VANTAGE_API_KEY", "").strip() or None
