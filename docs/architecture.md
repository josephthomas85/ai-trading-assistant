# Architecture

The first implementation uses a pragmatic modular monolith for the backend while preserving service boundaries that can be extracted into independent services later.

## Runtime Services

- `frontend`: Next.js, React, TypeScript, Tailwind CSS, PWA metadata.
- `backend`: FastAPI REST API and future WebSocket gateway.
- `postgres`: user, portfolio, watchlist, trade, alert, strategy, and settings data.
- `timescale`: tick, candle, indicator, scanner, options, futures, and market snapshot data.
- `redis`: live price cache, active trades, notifications, and session cache.
- `minio`: local S3-compatible storage for future raw datasets, model artifacts, and large exports.

## Persistence Rules

JSON files are not used as the system of record. JSON/JSONB is acceptable inside PostgreSQL or TimescaleDB columns for flexible feature maps, strategy rules, report content, and indicator bundles because the records still live in managed databases.

- PostgreSQL: users, portfolios, watchlists, trades, alerts, settings, reports, strategies.
- TimescaleDB: candles, tick data, technical indicators, scanner results, market snapshots.
- Redis: live prices, WebSocket cache, active trades, session data, notification queues.
- S3-compatible object storage: raw historical dumps, model artifacts, backtest exports.

## Backend Modules

- Market data service: produces normalized snapshots.
- Market ingestion service: writes candles and market snapshots to TimescaleDB.
- Authentication service: hashes passwords and issues signed access tokens.
- Repositories: isolate PostgreSQL and TimescaleDB reads/writes from API controllers.
- Technical indicator service: calculates SMA, EMA, RSI, MACD, ATR, VWAP, ADX, Bollinger Bands, OBV, CCI, Stochastic RSI, Supertrend direction, trend, momentum, and a scanner score.
- Scanner service: ranks intraday opportunities.
- Live price service: writes latest prices to TimescaleDB and mirrors them into Redis with a short TTL.
- Strategy engine: evaluates Momentum Breakout, VWAP Reversal, Opening Range Breakout, and Pullback setups.
- Backtesting service: replays candle data, applies strategy signals, models slippage/costs, reports risk metrics, and persists run summaries to PostgreSQL.
- Prediction service: emits buy, hold, or sell decisions with confidence and reasoning.
- Explainability layer: attaches chart, indicator, volume, news, and risk evidence to every probability output.
- Risk management service: calculates stop-loss, target, risk reward, and position sizing.
- Trade monitor: tracks active trades and returns hold, exit, partial exit, or trail-stop guidance.

## iOS Support

The frontend is responsive-first and includes safe-area padding for modern iPhones. The viewport, manifest, and touch target sizing are configured for iPhone 15 Pro class devices.

## Phase Completion Notes

Phase 1 is complete at the backend foundation level: project setup, auth endpoints, database schemas, Alembic migration scaffolding, Postgres repositories, Timescale ingestion, Redis live-price cache, Docker services, and test coverage are in place.

Phase 2 is complete at the MVP product level: indicator calculation, indicator persistence, scanner scoring, Timescale-backed scanner reads, scanner result persistence, and dashboard API wiring are in place. Future hardening can still add exchange-grade market adapters and WebSocket streaming.

Phase 3 is started at the foundation level: strategy interfaces, four initial strategies, backtest replay, risk metrics, API endpoints, tests, and a dashboard summary are in place.
