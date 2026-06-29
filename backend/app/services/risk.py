from app.core.config import Settings


class RiskManagementService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def position_size_pct(self, confidence: float, risk_score: str) -> float:
        score_multiplier = {"Low": 1.0, "Medium": 0.75, "High": 0.45}.get(risk_score, 0.5)
        confidence_multiplier = max(0.25, min(confidence, 0.85))
        return round(self.settings.risk_per_trade_pct * score_multiplier * confidence_multiplier, 2)

    def long_bracket(self, entry_price: float, atr_pct: float = 0.65) -> tuple[float, float]:
        stop_loss = round(entry_price * (1 - atr_pct / 100), 2)
        target = round(entry_price * (1 + (atr_pct * 2.1) / 100), 2)
        return stop_loss, target
