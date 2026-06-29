from collections.abc import Sequence

from app.models.trading import BacktestResult, BacktestTrade, TradeAction
from app.services.strategies import StrategyEngine
from app.services.technical_indicators import CandlePoint


class BacktestingService:
    def __init__(self, strategy_engine: StrategyEngine | None = None) -> None:
        self.strategy_engine = strategy_engine or StrategyEngine()

    def run(
        self,
        symbol: str,
        strategy: str,
        timeframe: str,
        candles: Sequence[CandlePoint],
        initial_capital: float,
        risk_per_trade_pct: float,
        slippage_pct: float,
        costs_pct: float,
    ) -> BacktestResult:
        trades: list[BacktestTrade] = []
        equity = initial_capital
        peak = initial_capital
        max_drawdown = 0.0
        open_trade: dict | None = None

        for index in range(35, len(candles)):
            candle = candles[index]
            if open_trade:
                exit_price = None
                exit_reason = ""
                if candle.low <= open_trade["stop_loss"]:
                    exit_price = open_trade["stop_loss"]
                    exit_reason = "stop_loss"
                elif candle.high >= open_trade["target"]:
                    exit_price = open_trade["target"]
                    exit_reason = "target"
                elif index - open_trade["entry_index"] >= 20:
                    exit_price = candle.close
                    exit_reason = "time_exit"

                if exit_price is not None:
                    adjusted_exit = exit_price * (1 - (slippage_pct + costs_pct) / 100)
                    pnl = (adjusted_exit - open_trade["entry_price"]) * open_trade["quantity"]
                    equity += pnl
                    peak = max(peak, equity)
                    max_drawdown = max(max_drawdown, (peak - equity) / peak)
                    trades.append(
                        BacktestTrade(
                            symbol=symbol.upper(),
                            strategy=strategy,
                            side=TradeAction.buy,
                            entry_index=open_trade["entry_index"],
                            exit_index=index,
                            entry_price=round(open_trade["entry_price"], 4),
                            exit_price=round(adjusted_exit, 4),
                            pnl=round(pnl, 2),
                            pnl_pct=round((adjusted_exit - open_trade["entry_price"]) / open_trade["entry_price"] * 100, 2),
                            exit_reason=exit_reason,
                        )
                    )
                    open_trade = None
                continue

            signal = self.strategy_engine.evaluate(strategy, symbol, timeframe, candles[: index + 1])
            if signal.action == TradeAction.buy and signal.entry and signal.stop_loss and signal.target:
                risk_per_share = signal.entry - signal.stop_loss
                if risk_per_share <= 0:
                    continue
                risk_capital = equity * (risk_per_trade_pct / 100)
                quantity = risk_capital / risk_per_share
                adjusted_entry = signal.entry * (1 + (slippage_pct + costs_pct) / 100)
                open_trade = {
                    "entry_index": index,
                    "entry_price": adjusted_entry,
                    "stop_loss": signal.stop_loss,
                    "target": signal.target,
                    "quantity": quantity,
                }

        wins = [trade.pnl for trade in trades if trade.pnl > 0]
        losses = [abs(trade.pnl) for trade in trades if trade.pnl < 0]
        total_pnl = sum(trade.pnl for trade in trades)
        win_rate = len(wins) / len(trades) if trades else 0.0
        profit_factor = sum(wins) / sum(losses) if losses else (sum(wins) if wins else 0.0)
        expectancy = total_pnl / len(trades) if trades else 0.0

        return BacktestResult(
            symbol=symbol.upper(),
            strategy=strategy,
            trades=trades,
            win_rate=round(win_rate, 4),
            profit_factor=round(profit_factor, 4),
            max_drawdown=round(max_drawdown, 4),
            expectancy=round(expectancy, 2),
            total_pnl=round(total_pnl, 2),
            disclaimer="Backtests are historical simulations and do not guarantee future performance.",
        )
