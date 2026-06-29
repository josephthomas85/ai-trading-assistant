from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, Index, Numeric, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class MarketBase(DeclarativeBase):
    pass


class Candle(MarketBase):
    __tablename__ = "candles"
    __table_args__ = (
        Index("ix_candles_symbol_timeframe_ts", "symbol", "timeframe", "ts"),
    )

    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    symbol: Mapped[str] = mapped_column(String(32), primary_key=True)
    timeframe: Mapped[str] = mapped_column(String(12), primary_key=True)
    open: Mapped[float] = mapped_column(Numeric(18, 4))
    high: Mapped[float] = mapped_column(Numeric(18, 4))
    low: Mapped[float] = mapped_column(Numeric(18, 4))
    close: Mapped[float] = mapped_column(Numeric(18, 4))
    volume: Mapped[float] = mapped_column(Numeric(24, 4), default=0)
    vwap: Mapped[float | None] = mapped_column(Numeric(18, 4), nullable=True)


class TickData(MarketBase):
    __tablename__ = "tick_data"
    __table_args__ = (
        Index("ix_tick_data_symbol_ts", "symbol", "ts"),
    )

    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    symbol: Mapped[str] = mapped_column(String(32), primary_key=True)
    price: Mapped[float] = mapped_column(Numeric(18, 4))
    quantity: Mapped[float | None] = mapped_column(Numeric(24, 4), nullable=True)
    bid: Mapped[float | None] = mapped_column(Numeric(18, 4), nullable=True)
    ask: Mapped[float | None] = mapped_column(Numeric(18, 4), nullable=True)


class TechnicalIndicator(MarketBase):
    __tablename__ = "technical_indicators"
    __table_args__ = (
        Index("ix_technical_indicators_symbol_timeframe_ts", "symbol", "timeframe", "ts"),
    )

    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    symbol: Mapped[str] = mapped_column(String(32), primary_key=True)
    timeframe: Mapped[str] = mapped_column(String(12), primary_key=True)
    values: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)


class ScannerResultRecord(MarketBase):
    __tablename__ = "scanner_results"
    __table_args__ = (
        Index("ix_scanner_results_strategy_ts", "strategy", "ts"),
    )

    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    symbol: Mapped[str] = mapped_column(String(32), primary_key=True)
    strategy: Mapped[str] = mapped_column(String(120), primary_key=True)
    action: Mapped[str] = mapped_column(String(20))
    success_probability: Mapped[float] = mapped_column(Numeric(5, 4))
    risk_score: Mapped[str] = mapped_column(String(40))
    features: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)


class LivePrice(MarketBase):
    __tablename__ = "live_prices"

    symbol: Mapped[str] = mapped_column(String(32), primary_key=True)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    price: Mapped[float] = mapped_column(Numeric(18, 4))
    change_pct: Mapped[float | None] = mapped_column(Numeric(8, 4), nullable=True)
    source: Mapped[str] = mapped_column(String(80), default="manual")


class MarketSnapshot(MarketBase):
    __tablename__ = "market_snapshots"

    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    region: Mapped[str] = mapped_column(String(16), primary_key=True)
    regime: Mapped[str] = mapped_column(String(80))
    indices: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)
    breadth: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)
    macro: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)
