# AI Intraday Trading Assistant

A modular starter for an AI-powered intraday trading assistant. The app is designed to estimate probabilities, explain recommendations, monitor risk, and avoid any promise of guaranteed profit.

## What Is Included

- Mobile-first Next.js frontend tuned for iPhone 15 Pro dimensions.
- FastAPI backend with health, market snapshot, scanner, recommendation, and active trade endpoints.
- Clean service boundaries for market data, strategies, prediction, risk, and trade monitoring.
- Docker Compose for frontend, backend, PostgreSQL, TimescaleDB-compatible PostgreSQL image, and Redis.
- Database models for PostgreSQL app data and TimescaleDB market data.
- Redis client wiring for live prices, WebSocket cache, active trades, sessions, and queues.
- S3-compatible object storage boundary for future raw datasets, model artifacts, and exports.
- PWA manifest so the frontend can be added to the iOS home screen.

## Quick Start

```bash
cp .env.example .env
docker compose up --build
```

Frontend: http://localhost:3000

Backend: http://localhost:8000/docs

## Development Without Docker

Frontend:

```bash
cd frontend
npm install
npm run dev
```

Backend:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

## Safety

This assistant does not provide financial guarantees. All outputs are probability-based educational decision support. Users must confirm every trade and remain responsible for broker execution.

## Persistence

The app should not persist trading or market history in JSON files. Use:

- PostgreSQL for users, portfolios, watchlists, trades, alerts, settings, reports, and strategies.
- TimescaleDB for candles, tick data, indicators, scanner results, and market snapshots.
- Redis for live prices, WebSocket cache, active trades, session data, and notification queues.
- S3-compatible object storage later for raw historical dumps, model artifacts, and large backtest exports.

## Phase 1 API Surface

- `POST /api/auth/register`: create a user and return a signed access token.
- `POST /api/auth/login`: verify credentials and return a signed access token.
- `POST /api/watchlists`: create a database-backed watchlist.
- `GET /api/users/{user_id}/watchlists`: list a user's watchlists.
- `POST /api/trades`: create a planned or active trade record.
- `GET /api/users/{user_id}/trades/active`: list database-backed planned/active trades.
- `POST /api/market/live-prices`: store a live price in TimescaleDB and Redis.
- `GET /api/market/live-prices/{symbol}`: read a live price from Redis first, then database.
- `POST /api/market/candles`: ingest candles into TimescaleDB.
- `GET /api/market/candles/{symbol}`: read recent candles from TimescaleDB.
- `POST /api/market/snapshot`: store a TimescaleDB market snapshot.

App database migrations live in `backend/migrations` and run with Alembic. Timescale hypertables are initialized by `backend/app/db/timescale_schema.sql` in Docker.

## Phase 2 Foundations

- Technical indicator engine for SMA, EMA, RSI, MACD, ATR, VWAP, ADX, Bollinger Bands, OBV, CCI, Stochastic RSI, Supertrend direction, trend, momentum, and scoring.
- Scanner output now includes indicator-derived score, trend, momentum, RSI, VWAP, and EMA context.
- `GET /api/indicators/{symbol}`: compute and persist an indicator snapshot from TimescaleDB candles, with demo fallback data.
- `GET /api/scanner` and `POST /api/scanner`: scan TimescaleDB candle data, persist scanner results, and fall back to demo candles only when no market data exists.
- Frontend dashboard now reads scanner, recommendation, and active trade data from the API with build-safe fallbacks.

## Phase 3 Foundations

- Strategy engine with Momentum Breakout, VWAP Reversal, Opening Range Breakout, and Pullback strategies.
- `GET /api/strategies`: list available strategy IDs and labels.
- `POST /api/strategies/evaluate`: evaluate a strategy against recent TimescaleDB candles.
- Backtesting engine replays candles, applies strategy signals, models slippage/costs, and reports win rate, profit factor, max drawdown, expectancy, and total PnL.
- `POST /api/backtests/run`: run and persist a historical simulation with explicit uncertainty disclaimer.
- `GET /api/backtests`: list recent persisted backtest runs.
- Frontend dashboard includes a compact backtest summary panel.

## Explainable Predictions

Recommendations return both probability and evidence. Each prediction includes structured proof items for chart behavior, indicators, volume, risk controls, and news filters, plus the method used to convert evidence into confidence. The UI renders this so users can inspect why the assistant produced a probability instead of seeing a black-box percentage.
