from collections.abc import Sequence
from dataclasses import dataclass
from math import sqrt

from app.models.trading import IndicatorSnapshot


@dataclass(frozen=True)
class CandlePoint:
    symbol: str
    timeframe: str
    open: float
    high: float
    low: float
    close: float
    volume: float
    vwap: float | None = None


class TechnicalIndicatorService:
    def snapshot(self, symbol: str, timeframe: str, candles: Sequence[CandlePoint]) -> IndicatorSnapshot:
        if not candles:
            raise ValueError("At least one candle is required")

        closes = [float(candle.close) for candle in candles]
        highs = [float(candle.high) for candle in candles]
        lows = [float(candle.low) for candle in candles]
        volumes = [float(candle.volume) for candle in candles]
        latest_close = closes[-1]

        sma_20 = self.sma(closes, 20)
        ema_9 = self.ema(closes, 9)
        ema_20 = self.ema(closes, 20)
        rsi_14 = self.rsi(closes, 14)
        macd_line, macd_signal = self.macd(closes)
        atr_14 = self.atr(highs, lows, closes, 14)
        vwap = candles[-1].vwap or self.session_vwap(candles)
        adx_14 = self.adx(highs, lows, closes, 14)
        bollinger_upper, bollinger_middle, bollinger_lower = self.bollinger_bands(closes, 20)
        obv = self.obv(closes, volumes)
        cci_20 = self.cci(highs, lows, closes, 20)
        stochastic_rsi_14 = self.stochastic_rsi(closes, 14)
        supertrend = self.supertrend(close=latest_close, atr=atr_14, ema_20=ema_20)

        trend = self.trend(latest_close, ema_9, ema_20, vwap)
        momentum = self.momentum(rsi_14, macd_line, macd_signal, stochastic_rsi_14)
        score = self.score(
            close=latest_close,
            ema_9=ema_9,
            ema_20=ema_20,
            rsi_14=rsi_14,
            macd=macd_line,
            macd_signal=macd_signal,
            vwap=vwap,
            adx_14=adx_14,
            stochastic_rsi_14=stochastic_rsi_14,
            supertrend=supertrend,
            volume=volumes[-1],
            average_volume=sum(volumes[-20:]) / min(len(volumes), 20),
        )

        return IndicatorSnapshot(
            symbol=symbol.upper(),
            timeframe=timeframe,
            close=round(latest_close, 4),
            sma_20=self.round_optional(sma_20),
            ema_9=self.round_optional(ema_9),
            ema_20=self.round_optional(ema_20),
            rsi_14=self.round_optional(rsi_14),
            macd=self.round_optional(macd_line),
            macd_signal=self.round_optional(macd_signal),
            atr_14=self.round_optional(atr_14),
            vwap=self.round_optional(vwap),
            adx_14=self.round_optional(adx_14),
            bollinger_upper=self.round_optional(bollinger_upper),
            bollinger_middle=self.round_optional(bollinger_middle),
            bollinger_lower=self.round_optional(bollinger_lower),
            obv=self.round_optional(obv),
            cci_20=self.round_optional(cci_20),
            stochastic_rsi_14=self.round_optional(stochastic_rsi_14),
            supertrend=supertrend,
            trend=trend,
            momentum=momentum,
            score=round(score, 2),
        )

    @staticmethod
    def sma(values: Sequence[float], period: int) -> float | None:
        if len(values) < period:
            return None
        return sum(values[-period:]) / period

    @staticmethod
    def ema(values: Sequence[float], period: int) -> float | None:
        if len(values) < period:
            return None
        multiplier = 2 / (period + 1)
        current = sum(values[:period]) / period
        for value in values[period:]:
            current = (value - current) * multiplier + current
        return current

    @staticmethod
    def rsi(values: Sequence[float], period: int) -> float | None:
        if len(values) <= period:
            return None
        gains: list[float] = []
        losses: list[float] = []
        for previous, current in zip(values[:-1], values[1:], strict=False):
            change = current - previous
            gains.append(max(change, 0))
            losses.append(abs(min(change, 0)))

        average_gain = sum(gains[:period]) / period
        average_loss = sum(losses[:period]) / period
        for gain, loss in zip(gains[period:], losses[period:], strict=False):
            average_gain = ((average_gain * (period - 1)) + gain) / period
            average_loss = ((average_loss * (period - 1)) + loss) / period

        if average_loss == 0:
            return 100.0
        relative_strength = average_gain / average_loss
        return 100 - (100 / (1 + relative_strength))

    def macd(self, values: Sequence[float]) -> tuple[float | None, float | None]:
        if len(values) < 35:
            return None, None
        macd_values: list[float] = []
        for index in range(26, len(values) + 1):
            window = values[:index]
            ema_12 = self.ema(window, 12)
            ema_26 = self.ema(window, 26)
            if ema_12 is not None and ema_26 is not None:
                macd_values.append(ema_12 - ema_26)
        macd_line = macd_values[-1] if macd_values else None
        signal = self.ema(macd_values, 9) if len(macd_values) >= 9 else None
        return macd_line, signal

    @staticmethod
    def atr(highs: Sequence[float], lows: Sequence[float], closes: Sequence[float], period: int) -> float | None:
        if len(closes) <= period:
            return None
        true_ranges: list[float] = []
        for index in range(1, len(closes)):
            high = highs[index]
            low = lows[index]
            previous_close = closes[index - 1]
            true_ranges.append(max(high - low, abs(high - previous_close), abs(low - previous_close)))
        return sum(true_ranges[-period:]) / period

    @staticmethod
    def bollinger_bands(values: Sequence[float], period: int, width: float = 2.0) -> tuple[float | None, float | None, float | None]:
        if len(values) < period:
            return None, None, None
        window = values[-period:]
        middle = sum(window) / period
        variance = sum((value - middle) ** 2 for value in window) / period
        deviation = sqrt(variance)
        return middle + (width * deviation), middle, middle - (width * deviation)

    @staticmethod
    def obv(closes: Sequence[float], volumes: Sequence[float]) -> float | None:
        if len(closes) < 2:
            return None
        current = 0.0
        for previous, close, volume in zip(closes[:-1], closes[1:], volumes[1:], strict=False):
            if close > previous:
                current += volume
            elif close < previous:
                current -= volume
        return current

    @staticmethod
    def cci(highs: Sequence[float], lows: Sequence[float], closes: Sequence[float], period: int) -> float | None:
        if len(closes) < period:
            return None
        typical_prices = [(high + low + close) / 3 for high, low, close in zip(highs, lows, closes, strict=False)]
        window = typical_prices[-period:]
        average = sum(window) / period
        mean_deviation = sum(abs(value - average) for value in window) / period
        if mean_deviation == 0:
            return 0.0
        return (window[-1] - average) / (0.015 * mean_deviation)

    def stochastic_rsi(self, closes: Sequence[float], period: int) -> float | None:
        if len(closes) < period * 2:
            return None
        rsi_values: list[float] = []
        for index in range(period + 1, len(closes) + 1):
            rsi_value = self.rsi(closes[:index], period)
            if rsi_value is not None:
                rsi_values.append(rsi_value)
        if len(rsi_values) < period:
            return None
        window = rsi_values[-period:]
        low = min(window)
        high = max(window)
        if high == low:
            return 50.0
        return ((window[-1] - low) / (high - low)) * 100

    @staticmethod
    def adx(highs: Sequence[float], lows: Sequence[float], closes: Sequence[float], period: int) -> float | None:
        if len(closes) <= period * 2:
            return None
        true_ranges: list[float] = []
        positive_dm: list[float] = []
        negative_dm: list[float] = []
        for index in range(1, len(closes)):
            up_move = highs[index] - highs[index - 1]
            down_move = lows[index - 1] - lows[index]
            positive_dm.append(up_move if up_move > down_move and up_move > 0 else 0)
            negative_dm.append(down_move if down_move > up_move and down_move > 0 else 0)
            true_ranges.append(
                max(
                    highs[index] - lows[index],
                    abs(highs[index] - closes[index - 1]),
                    abs(lows[index] - closes[index - 1]),
                )
            )
        dx_values: list[float] = []
        for index in range(period, len(true_ranges) + 1):
            tr_sum = sum(true_ranges[index - period:index])
            if tr_sum == 0:
                continue
            plus_di = 100 * (sum(positive_dm[index - period:index]) / tr_sum)
            minus_di = 100 * (sum(negative_dm[index - period:index]) / tr_sum)
            denominator = plus_di + minus_di
            if denominator:
                dx_values.append(100 * abs(plus_di - minus_di) / denominator)
        if len(dx_values) < period:
            return None
        return sum(dx_values[-period:]) / period

    @staticmethod
    def supertrend(close: float, atr: float | None, ema_20: float | None) -> str | None:
        if atr is None or ema_20 is None:
            return None
        if close > ema_20 + (atr * 0.35):
            return "bullish"
        if close < ema_20 - (atr * 0.35):
            return "bearish"
        return "neutral"

    @staticmethod
    def session_vwap(candles: Sequence[CandlePoint]) -> float | None:
        total_volume = sum(float(candle.volume) for candle in candles)
        if total_volume <= 0:
            return None
        total_value = sum(((candle.high + candle.low + candle.close) / 3) * candle.volume for candle in candles)
        return total_value / total_volume

    @staticmethod
    def trend(close: float, ema_9: float | None, ema_20: float | None, vwap: float | None) -> str:
        if ema_9 is not None and ema_20 is not None and vwap is not None:
            if close > ema_9 > ema_20 and close > vwap:
                return "bullish"
            if close < ema_9 < ema_20 and close < vwap:
                return "bearish"
        return "mixed"

    @staticmethod
    def momentum(
        rsi_14: float | None,
        macd: float | None,
        macd_signal: float | None,
        stochastic_rsi_14: float | None,
    ) -> str:
        if rsi_14 is None:
            return "unknown"
        if (
            macd is not None
            and macd_signal is not None
            and rsi_14 >= 55
            and macd > macd_signal
            and (stochastic_rsi_14 is None or stochastic_rsi_14 >= 55)
        ):
            return "expanding"
        if (
            macd is not None
            and macd_signal is not None
            and rsi_14 <= 45
            and macd < macd_signal
            and (stochastic_rsi_14 is None or stochastic_rsi_14 <= 45)
        ):
            return "fading"
        return "neutral"

    @staticmethod
    def score(
        close: float,
        ema_9: float | None,
        ema_20: float | None,
        rsi_14: float | None,
        macd: float | None,
        macd_signal: float | None,
        vwap: float | None,
        adx_14: float | None,
        stochastic_rsi_14: float | None,
        supertrend: str | None,
        volume: float,
        average_volume: float,
    ) -> float:
        score = 50.0
        if ema_9 is not None and ema_20 is not None:
            score += 12 if ema_9 > ema_20 else -12
            score += 8 if close > ema_9 else -8
        if vwap is not None:
            score += 10 if close > vwap else -10
        if rsi_14 is not None:
            if 55 <= rsi_14 <= 72:
                score += 10
            elif rsi_14 < 42 or rsi_14 > 78:
                score -= 10
        if macd is not None and macd_signal is not None:
            score += 8 if macd > macd_signal else -8
        if adx_14 is not None and adx_14 >= 22:
            score += 5
        if stochastic_rsi_14 is not None:
            if 55 <= stochastic_rsi_14 <= 85:
                score += 4
            elif stochastic_rsi_14 < 20:
                score -= 4
        if supertrend == "bullish":
            score += 6
        elif supertrend == "bearish":
            score -= 6
        if average_volume > 0 and volume > average_volume * 1.2:
            score += 6
        return max(0.0, min(100.0, score))

    @staticmethod
    def round_optional(value: float | None) -> float | None:
        return round(value, 4) if value is not None else None
