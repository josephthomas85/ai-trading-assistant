import asyncio

from app.repositories.app_data import BacktestRunRepository
from app.schemas.requests import BacktestRequest
from app.services.backtesting import BacktestingService
from app.services.scanner import demo_candles


class FakeSession:
    def __init__(self) -> None:
        self.added = None

    def add(self, value) -> None:
        self.added = value

    async def commit(self) -> None:
        return None

    async def refresh(self, value) -> None:
        return None


def test_backtest_repository_maps_result_to_storage_record() -> None:
    session = FakeSession()
    payload = BacktestRequest(symbol="RELIANCE", strategy="momentum_breakout")
    result = BacktestingService().run(
        symbol="RELIANCE",
        strategy="momentum_breakout",
        timeframe="1m",
        candles=demo_candles("RELIANCE") * 4,
        initial_capital=100000,
        risk_per_trade_pct=0.5,
        slippage_pct=0.03,
        costs_pct=0.05,
    )

    stored = asyncio.run(BacktestRunRepository(session).create(payload, result))

    assert stored is session.added
    assert stored.symbol == "RELIANCE"
    assert stored.strategy == "momentum_breakout"
    assert "win_rate" in stored.metrics
    assert isinstance(stored.trades, list)
