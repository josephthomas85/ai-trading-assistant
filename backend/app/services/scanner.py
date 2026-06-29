from app.models.trading import ScannerResult, TradeAction
from app.repositories.market_data import CandleRepository, ScannerResultRepository, TechnicalIndicatorRepository
from app.services.technical_indicators import CandlePoint, TechnicalIndicatorService


def demo_candles(symbol: str, timeframe: str = "1m") -> list[CandlePoint]:
    base = {
        "RELIANCE": 2500,
        "HDFCBANK": 1640,
        "INFY": 1510,
    }.get(symbol.upper(), 1000)
    closes = [
        base + value
        for value in [
            -8,
            -5,
            -3,
            -6,
            -1,
            2,
            4,
            3,
            7,
            10,
            12,
            15,
            13,
            17,
            19,
            24,
            22,
            27,
            31,
            35,
            34,
            38,
            42,
            46,
            44,
            49,
            53,
            56,
            59,
            63,
            61,
            66,
            70,
            73,
            76,
            82,
        ]
    ]
    if symbol.upper() == "INFY":
        closes = list(reversed(closes))

    return [
        CandlePoint(
            symbol=symbol,
            timeframe=timeframe,
            open=close - 2,
            high=close + 5,
            low=close - 6,
            close=close,
            volume=100_000 + (index * 6_500),
        )
        for index, close in enumerate(closes)
    ]


class ScannerService:
    def __init__(
        self,
        candle_repository: CandleRepository | None = None,
        indicator_repository: TechnicalIndicatorRepository | None = None,
        scanner_repository: ScannerResultRepository | None = None,
    ) -> None:
        self.candle_repository = candle_repository
        self.indicator_repository = indicator_repository
        self.scanner_repository = scanner_repository
        self.indicators = TechnicalIndicatorService()

    def top_intraday_setups(self) -> list[ScannerResult]:
        results: list[ScannerResult] = []
        for symbol in ("RELIANCE", "HDFCBANK", "INFY"):
            snapshot = self.indicators.snapshot(symbol=symbol, timeframe="1m", candles=demo_candles(symbol))
            results.append(self.result_from_snapshot(snapshot))
        return sorted(results, key=lambda item: item.success_probability, reverse=True)

    async def scan(self, symbols: list[str], timeframe: str = "1m", limit: int = 120) -> list[ScannerResult]:
        if self.candle_repository is None:
            return self.top_intraday_setups()

        requested_symbols = [symbol.upper() for symbol in symbols if symbol.strip()]
        if not requested_symbols:
            requested_symbols = await self.candle_repository.symbols_with_recent_candles(timeframe=timeframe)
        if not requested_symbols:
            requested_symbols = ["RELIANCE", "HDFCBANK", "INFY"]

        results: list[ScannerResult] = []
        for symbol in requested_symbols:
            stored = await self.candle_repository.recent(symbol=symbol, timeframe=timeframe, limit=limit)
            candles = [
                CandlePoint(
                    symbol=candle.symbol,
                    timeframe=candle.timeframe,
                    open=float(candle.open),
                    high=float(candle.high),
                    low=float(candle.low),
                    close=float(candle.close),
                    volume=float(candle.volume),
                    vwap=float(candle.vwap) if candle.vwap is not None else None,
                )
                for candle in stored
            ] or demo_candles(symbol=symbol, timeframe=timeframe)
            snapshot = self.indicators.snapshot(symbol=symbol, timeframe=timeframe, candles=candles)
            if self.indicator_repository is not None:
                await self.indicator_repository.upsert_snapshot(snapshot)
            results.append(self.result_from_snapshot(snapshot))

        ranked = sorted(results, key=lambda item: item.success_probability, reverse=True)
        if self.scanner_repository is not None:
            await self.scanner_repository.store_many(ranked)
        return ranked

    def result_from_snapshot(self, snapshot) -> ScannerResult:
        action = self.action_from_score(snapshot.score)
        expected_move = round(((snapshot.score - 50) / 100) * 2.2, 2)
        return ScannerResult(
            symbol=snapshot.symbol,
            action=action,
            success_probability=round(0.5 + abs(snapshot.score - 50) / 180, 2),
            expected_move_pct=expected_move,
            risk_score=self.risk_from_snapshot(snapshot.score, snapshot.atr_14),
            setup=self.setup_from_snapshot(snapshot.trend, snapshot.momentum),
            indicators={
                "score": snapshot.score,
                "rsi_14": snapshot.rsi_14,
                "ema_9": snapshot.ema_9,
                "ema_20": snapshot.ema_20,
                "vwap": snapshot.vwap,
                "adx_14": snapshot.adx_14,
                "cci_20": snapshot.cci_20,
                "stochastic_rsi_14": snapshot.stochastic_rsi_14,
                "supertrend": snapshot.supertrend,
                "trend": snapshot.trend,
                "momentum": snapshot.momentum,
            },
        )

    @staticmethod
    def action_from_score(score: float) -> TradeAction:
        if score >= 62:
            return TradeAction.buy
        if score <= 38:
            return TradeAction.sell
        return TradeAction.hold

    @staticmethod
    def risk_from_snapshot(score: float, atr_14: float | None) -> str:
        if atr_14 is not None and atr_14 > 18:
            return "High"
        if 45 <= score <= 58:
            return "Low"
        return "Medium"

    @staticmethod
    def setup_from_snapshot(trend: str, momentum: str) -> str:
        if trend == "bullish" and momentum == "expanding":
            return "EMA/VWAP momentum continuation"
        if trend == "bearish" and momentum == "fading":
            return "Relative weakness below moving averages"
        return "Mixed signal, wait for confirmation"
