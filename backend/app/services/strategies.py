from abc import ABC, abstractmethod
from collections.abc import Sequence

from app.models.trading import StrategySignal, TradeAction
from app.services.technical_indicators import CandlePoint, TechnicalIndicatorService


class TradingStrategy(ABC):
    name: str
    label: str

    @abstractmethod
    def evaluate(self, symbol: str, timeframe: str, candles: Sequence[CandlePoint]) -> StrategySignal:
        raise NotImplementedError

    @staticmethod
    def bracket(entry: float, stop: float, direction: TradeAction) -> tuple[float, float | None]:
        risk = abs(entry - stop)
        if risk <= 0:
            return entry, None
        target = entry + (risk * 2) if direction == TradeAction.buy else entry - (risk * 2)
        return round(target, 4), 2.0


class MomentumBreakoutStrategy(TradingStrategy):
    name = "momentum_breakout"
    label = "Momentum Breakout"

    def evaluate(self, symbol: str, timeframe: str, candles: Sequence[CandlePoint]) -> StrategySignal:
        snapshot = TechnicalIndicatorService().snapshot(symbol, timeframe, candles)
        recent_high = max(candle.high for candle in candles[-20:])
        entry = candles[-1].close
        stop = min(candle.low for candle in candles[-8:])
        target, rr = self.bracket(entry, stop, TradeAction.buy)
        if snapshot.score >= 64 and entry >= recent_high * 0.995:
            action = TradeAction.buy
            confidence = min(0.85, 0.55 + (snapshot.score - 50) / 100)
            reasoning = [
                "Indicator score confirms positive momentum.",
                "Price is pressing against the recent range high.",
                "Stop is placed below the short-term swing low.",
            ]
        else:
            action = TradeAction.hold
            confidence = 0.5
            reasoning = ["Momentum is not strong enough for a breakout entry."]
        return StrategySignal(
            strategy=self.name,
            symbol=symbol.upper(),
            action=action,
            entry=round(entry, 4) if action == TradeAction.buy else None,
            stop_loss=round(stop, 4) if action == TradeAction.buy else None,
            target=target if action == TradeAction.buy else None,
            confidence=round(confidence, 2),
            risk_reward=rr if action == TradeAction.buy else None,
            reasoning=reasoning,
        )


class VwapReversalStrategy(TradingStrategy):
    name = "vwap_reversal"
    label = "VWAP Reversal"

    def evaluate(self, symbol: str, timeframe: str, candles: Sequence[CandlePoint]) -> StrategySignal:
        snapshot = TechnicalIndicatorService().snapshot(symbol, timeframe, candles)
        entry = candles[-1].close
        stop = min(candle.low for candle in candles[-5:])
        target, rr = self.bracket(entry, stop, TradeAction.buy)
        if snapshot.vwap and candles[-2].close < snapshot.vwap < entry and 45 <= (snapshot.rsi_14 or 0) <= 62:
            return StrategySignal(
                strategy=self.name,
                symbol=symbol.upper(),
                action=TradeAction.buy,
                entry=round(entry, 4),
                stop_loss=round(stop, 4),
                target=target,
                confidence=0.62,
                risk_reward=rr,
                reasoning=["Price reclaimed VWAP after trading below it.", "RSI supports reversal without overextension."],
            )
        return StrategySignal(
            strategy=self.name,
            symbol=symbol.upper(),
            action=TradeAction.hold,
            confidence=0.5,
            reasoning=["VWAP reclaim conditions are not complete."],
        )


class OpeningRangeBreakoutStrategy(TradingStrategy):
    name = "opening_range_breakout"
    label = "Opening Range Breakout"

    def evaluate(self, symbol: str, timeframe: str, candles: Sequence[CandlePoint]) -> StrategySignal:
        if len(candles) < 20:
            return StrategySignal(strategy=self.name, symbol=symbol.upper(), action=TradeAction.hold, confidence=0.4, reasoning=["Not enough candles for opening range."])
        opening_range = candles[:15]
        range_high = max(candle.high for candle in opening_range)
        range_low = min(candle.low for candle in opening_range)
        entry = candles[-1].close
        target, rr = self.bracket(entry, range_low, TradeAction.buy)
        if entry > range_high and candles[-1].volume > sum(c.volume for c in candles[-20:]) / 20:
            return StrategySignal(
                strategy=self.name,
                symbol=symbol.upper(),
                action=TradeAction.buy,
                entry=round(entry, 4),
                stop_loss=round(range_low, 4),
                target=target,
                confidence=0.64,
                risk_reward=rr,
                reasoning=["Price broke above the opening range.", "Latest volume is above the 20-candle average."],
            )
        return StrategySignal(strategy=self.name, symbol=symbol.upper(), action=TradeAction.hold, confidence=0.5, reasoning=["Opening range breakout has not triggered."])


class PullbackStrategy(TradingStrategy):
    name = "pullback"
    label = "Pullback"

    def evaluate(self, symbol: str, timeframe: str, candles: Sequence[CandlePoint]) -> StrategySignal:
        snapshot = TechnicalIndicatorService().snapshot(symbol, timeframe, candles)
        entry = candles[-1].close
        stop = min(candle.low for candle in candles[-10:])
        target, rr = self.bracket(entry, stop, TradeAction.buy)
        if snapshot.trend == "bullish" and snapshot.ema_20 and entry >= snapshot.ema_20 and (snapshot.rsi_14 or 100) < 68:
            return StrategySignal(
                strategy=self.name,
                symbol=symbol.upper(),
                action=TradeAction.buy,
                entry=round(entry, 4),
                stop_loss=round(stop, 4),
                target=target,
                confidence=0.61,
                risk_reward=rr,
                reasoning=["Trend remains bullish.", "Price is holding near the 20 EMA after a pullback."],
            )
        return StrategySignal(strategy=self.name, symbol=symbol.upper(), action=TradeAction.hold, confidence=0.5, reasoning=["Pullback setup is not confirmed."])


class StrategyEngine:
    def __init__(self) -> None:
        self._strategies: dict[str, TradingStrategy] = {
            strategy.name: strategy
            for strategy in (
                MomentumBreakoutStrategy(),
                VwapReversalStrategy(),
                OpeningRangeBreakoutStrategy(),
                PullbackStrategy(),
            )
        }

    def list_strategies(self) -> list[dict[str, str]]:
        return [{"id": strategy.name, "name": strategy.label} for strategy in self._strategies.values()]

    def get(self, name: str) -> TradingStrategy:
        return self._strategies.get(name, self._strategies["momentum_breakout"])

    def evaluate(self, name: str, symbol: str, timeframe: str, candles: Sequence[CandlePoint]) -> StrategySignal:
        return self.get(name).evaluate(symbol=symbol, timeframe=timeframe, candles=candles)
