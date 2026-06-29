from app.models.trading import TradeAction
from app.services.backtesting import BacktestingService
from app.services.scanner import demo_candles
from app.services.strategies import StrategyEngine


def test_strategy_engine_lists_core_strategies() -> None:
    strategies = StrategyEngine().list_strategies()
    ids = {strategy["id"] for strategy in strategies}

    assert {"momentum_breakout", "vwap_reversal", "opening_range_breakout", "pullback"}.issubset(ids)


def test_momentum_strategy_returns_signal() -> None:
    signal = StrategyEngine().evaluate(
        "momentum_breakout",
        "RELIANCE",
        "1m",
        demo_candles("RELIANCE"),
    )

    assert signal.symbol == "RELIANCE"
    assert signal.action in {TradeAction.buy, TradeAction.hold}
    assert signal.reasoning


def test_backtest_result_has_risk_metrics() -> None:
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

    assert result.symbol == "RELIANCE"
    assert result.win_rate >= 0
    assert result.profit_factor >= 0
    assert "do not guarantee" in result.disclaimer
