from enum import StrEnum

from pydantic import BaseModel, Field


class TradeAction(StrEnum):
    buy = "Buy"
    hold = "Hold"
    sell = "Sell"


class ScannerResult(BaseModel):
    symbol: str
    action: TradeAction
    success_probability: float = Field(ge=0, le=1)
    expected_move_pct: float
    risk_score: str
    setup: str
    indicators: dict[str, float | str | None] = Field(default_factory=dict)


class IndicatorSnapshot(BaseModel):
    symbol: str
    timeframe: str
    close: float
    sma_20: float | None = None
    ema_9: float | None = None
    ema_20: float | None = None
    rsi_14: float | None = None
    macd: float | None = None
    macd_signal: float | None = None
    atr_14: float | None = None
    vwap: float | None = None
    adx_14: float | None = None
    bollinger_upper: float | None = None
    bollinger_middle: float | None = None
    bollinger_lower: float | None = None
    obv: float | None = None
    cci_20: float | None = None
    stochastic_rsi_14: float | None = None
    supertrend: str | None = None
    trend: str
    momentum: str
    score: float = Field(ge=0, le=100)


class PredictionEvidence(BaseModel):
    category: str
    label: str
    value: str
    impact: str
    interpretation: str


class Recommendation(BaseModel):
    symbol: str
    action: TradeAction
    confidence: float = Field(ge=0, le=1)
    success_probability: float = Field(ge=0, le=1)
    expected_move_pct: float
    expected_duration_minutes: int
    risk_score: str
    stop_loss: float
    target: float
    position_size_pct: float
    reasoning: list[str]
    evidence: list[PredictionEvidence] = Field(default_factory=list)
    method: list[str] = Field(default_factory=list)
    disclaimer: str


class ActiveTrade(BaseModel):
    id: str
    symbol: str
    side: str
    entry: float
    stop_loss: float
    target: float
    current_price: float
    monitor_action: str
    warning: str | None = None


class StrategySignal(BaseModel):
    strategy: str
    symbol: str
    action: TradeAction
    entry: float | None = None
    stop_loss: float | None = None
    target: float | None = None
    confidence: float = Field(ge=0, le=1)
    risk_reward: float | None = None
    reasoning: list[str] = Field(default_factory=list)


class BacktestTrade(BaseModel):
    symbol: str
    strategy: str
    side: TradeAction
    entry_index: int
    exit_index: int
    entry_price: float
    exit_price: float
    pnl: float
    pnl_pct: float
    exit_reason: str


class BacktestResult(BaseModel):
    symbol: str
    strategy: str
    trades: list[BacktestTrade]
    win_rate: float
    profit_factor: float
    max_drawdown: float
    expectancy: float
    total_pnl: float
    disclaimer: str
