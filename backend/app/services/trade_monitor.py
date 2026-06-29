from app.models.trading import ActiveTrade


class TradeMonitorService:
    def active_trades(self) -> list[ActiveTrade]:
        return [
            ActiveTrade(
                id="demo-1",
                symbol="TATASTEEL",
                side="Long",
                entry=184.2,
                stop_loss=181.8,
                target=188.9,
                current_price=186.35,
                monitor_action="Trail Stop",
                warning=None,
            ),
            ActiveTrade(
                id="demo-2",
                symbol="ICICIBANK",
                side="Long",
                entry=1124.5,
                stop_loss=1111.0,
                target=1151.0,
                current_price=1136.2,
                monitor_action="Hold",
                warning="Momentum is fading; watch VWAP and sector strength.",
            ),
        ]
