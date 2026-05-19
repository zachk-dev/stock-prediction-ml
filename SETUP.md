# Getting started (full stack, testing mode)

You already have the **UI** in `web/`. This guide wires up the **API** so both run together. No real market data or trained models yet — only plumbing and toy math.

## Run both apps (two terminals)

**Terminal 1 — API**

```bash
cd api
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

**Terminal 2 — UI**

```bash
cd web
echo 'NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000' > .env.local
npm run dev
```

Open http://localhost:3000 → **Load chart** → **Run prediction**.

With the API running, charts use **real Yahoo Finance data** by default (`MARKET_DATA_PROVIDER=auto`). If the network or provider fails, you still get **synthetic fallback** bars and a warning in the UI.

Optional: copy `api/.env.example` to `api/.env` and add `ALPHA_VANTAGE_API_KEY` for a second live source.

## Mental model

```
Browser  →  Next.js (Vercel locally)  →  HTTP  →  FastAPI  →  Pandas + placeholder logic
```

- **Next.js** = forms, chart, buttons.  
- **FastAPI** = URLs + validation + business logic.  
- **Pandas** = spreadsheet-like tables over price rows.  
- **“ML” later** = replace the few lines in `api/app/services/predict.py` with a real model file.

More detail: [`api/README.md`](api/README.md) and [`ARCHITECTURE.md`](ARCHITECTURE.md).
