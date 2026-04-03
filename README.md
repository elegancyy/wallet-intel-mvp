# Wallet Intelligence MVP

A minimal, modular MVP for a crypto wallet intelligence platform. It ingests wallet addresses, produces mock scores and signals, runs mocked backtests, and simulates paper trades. No real trading is performed.

## Stack

- Backend: FastAPI + PostgreSQL
- Frontend: React (Vite)
- Docker-based local setup

## Architecture (Folder Structure)

```
.
+- backend/
¦  +- app/
¦  ¦  +- api/            # FastAPI routers
¦  ¦  +- core/           # settings + error handling
¦  ¦  +- db/             # db session + init
¦  ¦  +- models/         # SQLAlchemy models
¦  ¦  +- schemas/        # Pydantic schemas
¦  ¦  +- services/       # mock services (scoring, signals, backtests, paper trades)
¦  +- tests/
¦  +- Dockerfile
¦  +- requirements.txt
+- frontend/
¦  +- src/
¦  +- Dockerfile
¦  +- package.json
+- docker-compose.yml
+- README.md
```

## Quickstart (Docker)

1. Set your environment variables (at minimum `ALCHEMY_API_KEY` if you want ingestion).
2. Start the database:

```bash
docker compose up -d db
```

3. Run migrations:

```bash
docker compose run --rm backend alembic upgrade head
```

4. Start the API + UI:

```bash
docker compose up --build backend frontend
```

5. Open the UI at [http://localhost:5173](http://localhost:5173)
6. API is at [http://localhost:8000](http://localhost:8000)
7. API docs at [http://localhost:8000/docs](http://localhost:8000/docs)

## Quickstart Verification

Migrations:

```bash
cd backend
alembic upgrade head
```

Backend tests:

```bash
cd backend
pytest
```

Frontend startup:

```bash
cd frontend
npm install
npm run dev
```

Full Docker startup:

```bash
docker compose up -d db
docker compose run --rm backend alembic upgrade head
docker compose up --build backend frontend
```

## Local Dev (No Docker)

Backend:

```bash
cd backend
python -m venv .venv
. .venv/bin/activate  # On Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

## Backend Configuration

Environment variables (see `backend/.env.example`):

- `DATABASE_URL` (PostgreSQL connection string)
- `CORS_ORIGINS` (comma-separated list)
- `ALLOWED_CHAINS` (comma-separated list, default: `ethereum,solana`)
- `ALCHEMY_API_KEY` (required for Ethereum ingestion)
- `ALCHEMY_BASE_URL` (optional, defaults to mainnet)

Runtime config endpoint:

- `GET /api/v1/config` returns allowed chains, provider availability, and MVP mode flags.

## Migrations (Alembic)

Apply migrations locally:

```bash
cd backend
alembic upgrade head
```

Create a new migration after model changes:

```bash
cd backend
alembic revision --autogenerate -m "describe change"
```

Docker (one-off migration run):

```bash
docker compose run --rm backend alembic upgrade head
```

## API Surface (MVP)

- `GET /api/v1/health`
- `GET /api/v1/config`
- `POST /api/v1/wallets`
- `GET /api/v1/wallets`
- `GET /api/v1/wallets/{wallet_id}`
- `GET /api/v1/wallets/{wallet_id}/score`
- `GET /api/v1/wallets/{wallet_id}/signals`
- `POST /api/v1/wallets/{wallet_id}/activity/ingest`
- `GET /api/v1/wallets/{wallet_id}/activity`
- `POST /api/v1/backtests`
- `GET /api/v1/backtests`
- `POST /api/v1/paper-trades`
- `GET /api/v1/paper-trades`

## Wallet Validation

- Wallets are deduplicated by `chain + address`.
- Basic format checks are enforced:
  - `ethereum`: `0x` + 40 hex chars
  - `solana`: base58, length 32-44
- Frontend wallet form includes a required chain selector and basic client-side validation.

## Error Shape

All API errors return a consistent structure:

```json
{
  "error": {
    "code": "validation_error",
    "message": "Request validation failed",
    "details": {"errors": []}
  }
}
```

## What Is Mocked

- Wallet scoring uses a deterministic, event-aware heuristic based on recent activity and returns a short explanation.
- Signal generation is a transparent rule-based engine using score, recency, volume, diversity, and inbound/outbound balance to emit buy/sell/hold/watch.
- Backtesting returns static metrics (no market data).
- Paper trading simulates order fills without exchange connectivity.

## API Keys Needed

- **Required now**: Alchemy API key for Ethereum ingestion.
- **Later** (when replacing mocks): market data provider and any additional chain APIs.

## MVP Flow (UI)

1. Add a wallet (chain + address).
2. Click **Ingest Activity** to pull recent Ethereum activity.
3. Click **Score** to compute an event-aware score.
4. Click **Signals** to generate the latest signal summary.
5. Use **Paper Trading** to simulate a trade (still mock-only).

## Tests

```bash
cd backend
pytest
```



## Ethereum Ingestion (Read-Only)

To ingest recent Ethereum wallet activity, set an Alchemy API key:

- `ALCHEMY_API_KEY` (required)
- `ALCHEMY_BASE_URL` (optional, default `https://eth-mainnet.g.alchemy.com/v2`)

Example `.env` entry:

```bash
ALCHEMY_API_KEY=your_key_here
```

Ingest endpoints:

- `POST /api/v1/wallets/{wallet_id}/activity/ingest?limit=25`
- `GET /api/v1/wallets/{wallet_id}/activity`

UI notes:
- Use the "Ingest Activity" action in the wallet list to pull events.
- Latest scores include a short explanation string.
- Signals are displayed as a compact summary with type, confidence, explanation, wallet, and timestamp.
- Scores are displayed as a compact summary with the explanation.

