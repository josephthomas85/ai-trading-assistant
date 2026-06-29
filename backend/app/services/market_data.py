class MarketDataService:
    def get_snapshot(self) -> dict:
        return {
            "indices": {
                "nifty": {"price": 23842.7, "change_pct": 0.42},
                "bank_nifty": {"price": 51210.2, "change_pct": 0.31},
                "india_vix": {"price": 13.8, "change_pct": -2.1},
            },
            "regime": "mild bullish",
            "updated_at": "live-demo",
        }
