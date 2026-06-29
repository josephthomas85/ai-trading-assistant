from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class RecommendationRequest(BaseModel):
    symbol: str = Field(min_length=1, max_length=20)
    capital: float = Field(gt=0)
    entry_price: float = Field(gt=0)


class RegisterUserRequest(BaseModel):
    email: EmailStr
    display_name: str = Field(min_length=1, max_length=120)
    password: str = Field(min_length=10, max_length=256)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=256)


class WatchlistCreateRequest(BaseModel):
    user_id: UUID
    name: str = Field(min_length=1, max_length=120)
    symbols: list[str] = Field(default_factory=list)


class TradeCreateRequest(BaseModel):
    user_id: UUID
    portfolio_id: UUID | None = None
    symbol: str = Field(min_length=1, max_length=32)
    side: str = Field(pattern="^(Long|Short)$")
    entry_price: float | None = Field(default=None, gt=0)
    stop_loss: float | None = Field(default=None, gt=0)
    target: float | None = Field(default=None, gt=0)
    quantity: float | None = Field(default=None, gt=0)
    ai_confidence: float | None = Field(default=None, ge=0, le=1)
    reasoning: list[str] = Field(default_factory=list)


class CandleIngestItem(BaseModel):
    ts: datetime
    symbol: str = Field(min_length=1, max_length=32)
    timeframe: str = Field(min_length=1, max_length=12)
    open: float
    high: float
    low: float
    close: float
    volume: float = Field(default=0, ge=0)
    vwap: float | None = None


class CandleIngestRequest(BaseModel):
    candles: list[CandleIngestItem] = Field(min_length=1, max_length=5000)


class MarketSnapshotIngestRequest(BaseModel):
    ts: datetime
    region: str = Field(min_length=1, max_length=16)
    regime: str = Field(min_length=1, max_length=80)
    indices: dict = Field(default_factory=dict)
    breadth: dict = Field(default_factory=dict)
    macro: dict = Field(default_factory=dict)


class LivePriceIngestRequest(BaseModel):
    symbol: str = Field(min_length=1, max_length=32)
    price: float = Field(gt=0)
    ts: datetime
    change_pct: float | None = None
    source: str = Field(default="manual", max_length=80)


class ScannerRequest(BaseModel):
    symbols: list[str] = Field(default_factory=lambda: ["RELIANCE", "HDFCBANK", "INFY"])
    timeframe: str = Field(default="1m", min_length=1, max_length=12)
    limit: int = Field(default=120, ge=35, le=1000)


class StrategyEvaluateRequest(BaseModel):
    symbol: str = Field(min_length=1, max_length=32)
    strategy: str = Field(default="momentum_breakout", min_length=1, max_length=80)
    timeframe: str = Field(default="1m", min_length=1, max_length=12)
    limit: int = Field(default=120, ge=35, le=1000)


class BacktestRequest(BaseModel):
    user_id: UUID | None = None
    symbol: str = Field(min_length=1, max_length=32)
    strategy: str = Field(default="momentum_breakout", min_length=1, max_length=80)
    timeframe: str = Field(default="1m", min_length=1, max_length=12)
    limit: int = Field(default=240, ge=60, le=5000)
    initial_capital: float = Field(default=100000, gt=0)
    risk_per_trade_pct: float = Field(default=0.5, gt=0, le=5)
    slippage_pct: float = Field(default=0.03, ge=0, le=1)
    costs_pct: float = Field(default=0.05, ge=0, le=2)
