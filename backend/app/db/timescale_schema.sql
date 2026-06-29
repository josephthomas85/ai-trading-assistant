CREATE EXTENSION IF NOT EXISTS timescaledb;

CREATE TABLE IF NOT EXISTS candles (
  ts timestamptz NOT NULL,
  symbol text NOT NULL,
  timeframe text NOT NULL,
  open numeric(18, 4) NOT NULL,
  high numeric(18, 4) NOT NULL,
  low numeric(18, 4) NOT NULL,
  close numeric(18, 4) NOT NULL,
  volume numeric(24, 4) NOT NULL DEFAULT 0,
  vwap numeric(18, 4),
  PRIMARY KEY (ts, symbol, timeframe)
);
SELECT create_hypertable('candles', 'ts', if_not_exists => TRUE);

CREATE TABLE IF NOT EXISTS tick_data (
  ts timestamptz NOT NULL,
  symbol text NOT NULL,
  price numeric(18, 4) NOT NULL,
  quantity numeric(24, 4),
  bid numeric(18, 4),
  ask numeric(18, 4),
  PRIMARY KEY (ts, symbol)
);
SELECT create_hypertable('tick_data', 'ts', if_not_exists => TRUE);

CREATE TABLE IF NOT EXISTS technical_indicators (
  ts timestamptz NOT NULL,
  symbol text NOT NULL,
  timeframe text NOT NULL,
  values jsonb NOT NULL DEFAULT '{}'::jsonb,
  PRIMARY KEY (ts, symbol, timeframe)
);
SELECT create_hypertable('technical_indicators', 'ts', if_not_exists => TRUE);

CREATE TABLE IF NOT EXISTS scanner_results (
  ts timestamptz NOT NULL,
  symbol text NOT NULL,
  strategy text NOT NULL,
  action text NOT NULL,
  success_probability numeric(5, 4) NOT NULL,
  risk_score text NOT NULL,
  features jsonb NOT NULL DEFAULT '{}'::jsonb,
  PRIMARY KEY (ts, symbol, strategy)
);
SELECT create_hypertable('scanner_results', 'ts', if_not_exists => TRUE);

CREATE TABLE IF NOT EXISTS market_snapshots (
  ts timestamptz NOT NULL,
  region text NOT NULL,
  regime text NOT NULL,
  indices jsonb NOT NULL DEFAULT '{}'::jsonb,
  breadth jsonb NOT NULL DEFAULT '{}'::jsonb,
  macro jsonb NOT NULL DEFAULT '{}'::jsonb,
  PRIMARY KEY (ts, region)
);
SELECT create_hypertable('market_snapshots', 'ts', if_not_exists => TRUE);

CREATE TABLE IF NOT EXISTS live_prices (
  symbol text PRIMARY KEY,
  ts timestamptz NOT NULL,
  price numeric(18, 4) NOT NULL,
  change_pct numeric(8, 4),
  source text NOT NULL DEFAULT 'manual'
);
